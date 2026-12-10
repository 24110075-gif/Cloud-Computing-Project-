import os
from datetime import datetime, timezone
from common.db import get_dynamodb_client
from common.response import api_response


def lambda_handler(event, context):
    """GET /health - Verify API availability and DynamoDB table status."""
    table_name = os.environ.get("TABLE_NAME", "")
    environment = os.environ.get("ENVIRONMENT", "dev")

    if not table_name:
        return api_response(503, {"status": "unhealthy", "reason": "Missing TABLE_NAME"})

    try:
        client = get_dynamodb_client()
        desc = client.describe_table(TableName=table_name)
        table_status = desc["Table"]["TableStatus"]
        return api_response(
            200,
            {
                "status": "healthy",
                "environment": environment,
                "dynamodb": table_status,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )
    except Exception as exc:
        return api_response(
            503,
            {
                "status": "unhealthy",
                "environment": environment,
                "error": str(exc),
            },
        )
