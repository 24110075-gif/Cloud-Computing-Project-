from boto3.dynamodb.conditions import Key
from common.db import get_table
from common.response import api_response


def lambda_handler(event, context):
    """GET /doctors - List simulated doctors, optionally filtered by specialty."""
    table = get_table()
    params = event.get("queryStringParameters") or {}
    specialty = params.get("specialty")

    resp = table.query(
        IndexName="GSI1",
        KeyConditionExpression=Key("GSI1PK").eq("DOCTORS"),
    )
    items = resp.get("Items", [])

    if specialty:
        items = [d for d in items if d.get("specialty", "").lower() == specialty.lower()]

    return api_response(200, {"doctors": items, "count": len(items)})
