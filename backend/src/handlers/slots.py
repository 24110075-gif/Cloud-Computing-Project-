from boto3.dynamodb.conditions import Key
from common.db import get_table
from common.response import api_response


def lambda_handler(event, context):
    """GET /slots?doctorId=...&date=YYYY-MM-DD - List time slots for a doctor on a date."""
    params = event.get("queryStringParameters") or {}
    doctor_id = params.get("doctorId")
    date_str = params.get("date")

    if not doctor_id or not date_str:
        return api_response(400, {"message": "doctorId and date are required"})

    table = get_table()
    pk = f"DOCTOR#{doctor_id}#DATE#{date_str}"
    resp = table.query(
        KeyConditionExpression=Key("PK").eq(pk) & Key("SK").begins_with("SLOT#")
    )

    slots = resp.get("Items", [])
    return api_response(200, {"doctorId": doctor_id, "date": date_str, "slots": slots})
