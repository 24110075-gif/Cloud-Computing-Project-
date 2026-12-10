import os
import uuid
from datetime import datetime, timezone
from botocore.exceptions import ClientError
from common.db import get_dynamodb_client, get_sns_client, get_table
from common.response import api_response, parse_json_body


def _send_notification(subject: str, message: str) -> None:
    """Publish a simulated appointment notification to SNS when configured."""
    topic_arn = os.environ.get("SNS_TOPIC_ARN")
    if not topic_arn:
        return
    get_sns_client().publish(TopicArn=topic_arn, Subject=subject, Message=message)


def create_appointment(event: dict) -> dict:
    """POST /appointments - Atomically lock a slot and create an appointment."""
    body = parse_json_body(event)
    if not body:
        return api_response(400, {"message": "Invalid or empty JSON body"})

    required = ("doctorId", "date", "slot", "patientName", "patientPhone")
    missing = [field for field in required if not body.get(field)]
    if missing:
        return api_response(400, {"message": f"Missing fields: {', '.join(missing)}"})

    table_name = os.environ["TABLE_NAME"]
    appointment_id = str(uuid.uuid4())
    now_iso = datetime.now(timezone.utc).isoformat()

    slot_pk = f"DOCTOR#{body['doctorId']}#DATE#{body['date']}"
    slot_sk = f"SLOT#{body['slot']}"
    appt_pk = f"APPT#{appointment_id}"

    client = get_dynamodb_client()
    try:
        client.transact_write_items(
            TransactItems=[
                {
                    "Update": {
                        "TableName": table_name,
                        "Key": {"PK": {"S": slot_pk}, "SK": {"S": slot_sk}},
                        "UpdateExpression": "SET #st = :booked, appointmentId = :aid, updatedAt = :ts",
                        "ConditionExpression": "#st = :avail",
                        "ExpressionAttributeNames": {"#st": "status"},
                        "ExpressionAttributeValues": {
                            ":booked": {"S": "BOOKED"},
                            ":avail": {"S": "AVAILABLE"},
                            ":aid": {"S": appointment_id},
                            ":ts": {"S": now_iso},
                        },
                    }
                },
                {
                    "Put": {
                        "TableName": table_name,
                        "Item": {
                            "PK": {"S": appt_pk},
                            "SK": {"S": "METADATA"},
                            "GSI1PK": {"S": f"DATE#{body['date']}"},
                            "appointmentId": {"S": appointment_id},
                            "doctorId": {"S": body["doctorId"]},
                            "date": {"S": body["date"]},
                            "slot": {"S": body["slot"]},
                            "patientName": {"S": body["patientName"]},
                            "patientPhone": {"S": body["patientPhone"]},
                            "status": {"S": "CONFIRMED"},
                            "createdAt": {"S": now_iso},
                        },
                        "ConditionExpression": "attribute_not_exists(PK)",
                    }
                },
            ]
        )
    except ClientError as exc:
        code = exc.response["Error"]["Code"]
        if code in ("TransactionCanceledException", "ConditionalCheckFailedException"):
            return api_response(
                409,
                {"message": "Slot is no longer available (Conflict)", "slot": body["slot"]},
            )
        raise

    _send_notification(
        subject="Clinic Appointment Confirmed",
        message=(
            f"Confirmed appointment {appointment_id} for {body['patientName']} "
            f"on {body['date']} at {body['slot']}."
        ),
    )

    return api_response(
        201,
        {
            "appointmentId": appointment_id,
            "status": "CONFIRMED",
            "doctorId": body["doctorId"],
            "date": body["date"],
            "slot": body["slot"],
        },
    )


def get_appointment(appointment_id: str) -> dict:
    """GET /appointments/{id} - Fetch simulated appointment details."""
    table = get_table()
    resp = table.get_item(Key={"PK": f"APPT#{appointment_id}", "SK": "METADATA"})
    item = resp.get("Item")
    if not item:
        return api_response(404, {"message": "Appointment not found"})
    return api_response(200, {"appointment": item})


def cancel_appointment(appointment_id: str) -> dict:
    """DELETE /appointments/{id} - Cancel an appointment and release its slot."""
    table = get_table()
    resp = table.get_item(Key={"PK": f"APPT#{appointment_id}", "SK": "METADATA"})
    appt = resp.get("Item")
    if not appt:
        return api_response(404, {"message": "Appointment not found"})

    if appt.get("status") == "CANCELLED":
        return api_response(409, {"message": "Appointment already cancelled"})

    table_name = os.environ["TABLE_NAME"]
    now_iso = datetime.now(timezone.utc).isoformat()
    slot_pk = f"DOCTOR#{appt['doctorId']}#DATE#{appt['date']}"
    slot_sk = f"SLOT#{appt['slot']}"

    client = get_dynamodb_client()
    try:
        client.transact_write_items(
            TransactItems=[
                {
                    "Update": {
                        "TableName": table_name,
                        "Key": {"PK": {"S": f"APPT#{appointment_id}"}, "SK": {"S": "METADATA"}},
                        "UpdateExpression": "SET #st = :cancelled, updatedAt = :ts",
                        "ConditionExpression": "#st = :confirmed",
                        "ExpressionAttributeNames": {"#st": "status"},
                        "ExpressionAttributeValues": {
                            ":cancelled": {"S": "CANCELLED"},
                            ":confirmed": {"S": "CONFIRMED"},
                            ":ts": {"S": now_iso},
                        },
                    }
                },
                {
                    "Update": {
                        "TableName": table_name,
                        "Key": {"PK": {"S": slot_pk}, "SK": {"S": slot_sk}},
                        "UpdateExpression": "SET #st = :avail, updatedAt = :ts REMOVE appointmentId",
                        "ConditionExpression": "appointmentId = :aid",
                        "ExpressionAttributeNames": {"#st": "status"},
                        "ExpressionAttributeValues": {
                            ":avail": {"S": "AVAILABLE"},
                            ":aid": {"S": appointment_id},
                            ":ts": {"S": now_iso},
                        },
                    }
                },
            ]
        )
    except ClientError as exc:
        if exc.response["Error"]["Code"] == "TransactionCanceledException":
            return api_response(409, {"message": "Cannot cancel appointment due to state conflict"})
        raise

    _send_notification(
        subject="Clinic Appointment Cancelled",
        message=f"Cancelled appointment {appointment_id} on {appt['date']} at {appt['slot']}.",
    )

    return api_response(200, {"appointmentId": appointment_id, "status": "CANCELLED"})


def lambda_handler(event, context):
    """Route HTTP API requests for /appointments endpoints."""
    http_method = event.get("requestContext", {}).get("http", {}).get("method") or event.get("httpMethod")
    path_params = event.get("pathParameters") or {}
    appointment_id = path_params.get("id")

    if http_method == "POST":
        return create_appointment(event)
    if http_method == "GET" and appointment_id:
        return get_appointment(appointment_id)
    if http_method == "DELETE" and appointment_id:
        return cancel_appointment(appointment_id)

    return api_response(400, {"message": f"Unsupported route: {http_method}"})
