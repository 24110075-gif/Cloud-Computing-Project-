import json
from decimal import Decimal
from typing import Any


class DecimalEncoder(json.JSONEncoder):
    """Encode DynamoDB Decimal values as int or float for JSON responses."""

    def default(self, obj: Any) -> Any:
        if isinstance(obj, Decimal):
            return int(obj) if obj % 1 == 0 else float(obj)
        return super().default(obj)


CORS_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET,POST,DELETE,OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type,Authorization",
}


def api_response(status_code: int, body: dict[str, Any]) -> dict[str, Any]:
    """Build a standard API Gateway JSON response with CORS headers."""
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body, cls=DecimalEncoder, ensure_ascii=False),
    }


def parse_json_body(event: dict[str, Any]) -> dict[str, Any] | None:
    """Parse JSON body safely from an API Gateway event."""
    raw = event.get("body")
    if not raw:
        return None
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None
