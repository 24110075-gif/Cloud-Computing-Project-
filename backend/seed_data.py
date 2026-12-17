import argparse
from datetime import datetime, timedelta, timezone
import boto3
from botocore.exceptions import ClientError

SIMULATED_DOCTORS = [
    {
        "doctorId": "DOC01",
        "name": "Dr. Nguyen Van An (Simulated)",
        "specialty": "Cardiology",
        "workingHours": "08:00-17:00",
    },
    {
        "doctorId": "DOC02",
        "name": "Dr. Tran Thi Binh (Simulated)",
        "specialty": "Dermatology",
        "workingHours": "08:00-17:00",
    },
    {
        "doctorId": "DOC03",
        "name": "Dr. Le Minh Chau (Simulated)",
        "specialty": "Pediatrics",
        "workingHours": "08:30-16:30",
    },
]

DEFAULT_SLOTS = ["08:30", "09:00", "09:30", "10:00", "14:00", "14:30", "15:00"]


def seed_doctors(table) -> int:
    """Insert or update simulated doctor profile items."""
    count = 0
    for doc in SIMULATED_DOCTORS:
        table.put_item(
            Item={
                "PK": f"DOCTOR#{doc['doctorId']}",
                "SK": "PROFILE",
                "GSI1PK": "DOCTORS",
                "doctorId": doc["doctorId"],
                "name": doc["name"],
                "specialty": doc["specialty"],
                "workingHours": doc["workingHours"],
            }
        )
        count += 1
    return count


def seed_slots(table, dates: list[str]) -> tuple[int, int]:
    """Insert simulated AVAILABLE time slots without overwriting already-booked slots."""
    created = 0
    skipped = 0
    for date_str in dates:
        for doc in SIMULATED_DOCTORS:
            for slot in DEFAULT_SLOTS:
                try:
                    table.put_item(
                        Item={
                            "PK": f"DOCTOR#{doc['doctorId']}#DATE#{date_str}",
                            "SK": f"SLOT#{slot}",
                            "doctorId": doc["doctorId"],
                            "date": date_str,
                            "slot": slot,
                            "status": "AVAILABLE",
                        },
                        ConditionExpression="attribute_not_exists(PK)",
                    )
                    created += 1
                except ClientError as exc:
                    if exc.response["Error"]["Code"] == "ConditionalCheckFailedException":
                        skipped += 1
                    else:
                        raise
    return created, skipped


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed simulated Doctors and TimeSlots into DynamoDB.")
    parser.add_argument("--table", default="clinic-appointments-dev", help="DynamoDB table name")
    parser.add_argument("--region", default="us-east-1", help="AWS Region")
    parser.add_argument(
        "--start-date",
        default=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        help="First date to seed slots (YYYY-MM-DD)",
    )
    parser.add_argument("--days", type=int, default=3, help="Number of consecutive days to seed")
    parser.add_argument(
        "--include-sample-date",
        action="store_true",
        default=True,
        help="Also ensure 2026-12-20 is seeded for component/load tests",
    )
    args = parser.parse_args()

    start_dt = datetime.strptime(args.start_date, "%Y-%m-%d").date()
    dates = [(start_dt + timedelta(days=i)).isoformat() for i in range(args.days)]
    if args.include_sample_date and "2026-12-20" not in dates:
        dates.append("2026-12-20")

    dynamodb = boto3.resource("dynamodb", region_name=args.region)
    table = dynamodb.Table(args.table)

    doc_count = seed_doctors(table)
    created_slots, skipped_slots = seed_slots(table, dates)

    print(
        f"Seeded {doc_count} doctors and {created_slots} new slots "
        f"(skipped {skipped_slots} existing slots) into '{args.table}' ({args.region}) for dates: {', '.join(dates)}"
    )


if __name__ == "__main__":
    main()
