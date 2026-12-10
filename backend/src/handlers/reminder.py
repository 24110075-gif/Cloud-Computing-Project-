import os
from datetime import datetime, timezone
from boto3.dynamodb.conditions import Key
from common.db import get_sns_client, get_table


def lambda_handler(event, context):
    """EventBridge-triggered handler to send simulated appointment reminders via SNS."""
    topic_arn = os.environ.get("SNS_TOPIC_ARN")
    if not topic_arn:
        return {"sent": 0, "reason": "Missing SNS_TOPIC_ARN"}

    target_date = (event or {}).get("date") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    table = get_table()
    resp = table.query(
        IndexName="GSI1",
        KeyConditionExpression=Key("GSI1PK").eq(f"DATE#{target_date}"),
    )

    sns = get_sns_client()
    sent = 0
    for appt in resp.get("Items", []):
        if appt.get("status") != "CONFIRMED":
            continue
        sns.publish(
            TopicArn=topic_arn,
            Subject="Clinic Appointment Reminder",
            Message=(
                f"Reminder: Appointment {appt['appointmentId']} for {appt['patientName']} "
                f"with doctor {appt['doctorId']} on {appt['date']} at {appt['slot']}."
            ),
        )
        sent += 1

    return {"date": target_date, "sent": sent}
