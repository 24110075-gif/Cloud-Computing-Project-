import json
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend/src")))

from handlers import doctors, health, reminder, slots  # noqa: E402


class TestClinicHandlers(unittest.TestCase):
    def setUp(self):
        os.environ["TABLE_NAME"] = "clinic-appointments-dev"
        os.environ["ENVIRONMENT"] = "dev"
        os.environ["SNS_TOPIC_ARN"] = "arn:aws:sns:us-east-1:123456789012:clinic-notifications-dev"

    @patch("handlers.health.get_dynamodb_client")
    def test_health_returns_200_when_table_active(self, mock_get_client):
        mock_client = MagicMock()
        mock_client.describe_table.return_value = {"Table": {"TableStatus": "ACTIVE"}}
        mock_get_client.return_value = mock_client

        resp = health.lambda_handler({}, None)
        self.assertEqual(resp["statusCode"], 200)
        body = json.loads(resp["body"])
        self.assertEqual(body["status"], "healthy")
        self.assertEqual(body["dynamodb"], "ACTIVE")

    @patch("handlers.doctors.get_table")
    def test_doctors_filters_by_specialty(self, mock_get_table):
        mock_table = MagicMock()
        mock_table.query.return_value = {
            "Items": [
                {"doctorId": "DOC01", "name": "Dr. An", "specialty": "Cardiology"},
                {"doctorId": "DOC02", "name": "Dr. Binh", "specialty": "Dermatology"},
            ]
        }
        mock_get_table.return_value = mock_table

        event = {"queryStringParameters": {"specialty": "cardiology"}}
        resp = doctors.lambda_handler(event, None)
        self.assertEqual(resp["statusCode"], 200)
        body = json.loads(resp["body"])
        self.assertEqual(body["count"], 1)
        self.assertEqual(body["doctors"][0]["doctorId"], "DOC01")

    def test_slots_missing_params_returns_400(self):
        resp = slots.lambda_handler({"queryStringParameters": {"doctorId": "DOC01"}}, None)
        self.assertEqual(resp["statusCode"], 400)

    @patch("handlers.reminder.get_sns_client")
    @patch("handlers.reminder.get_table")
    def test_reminder_publishes_only_confirmed_appointments(self, mock_get_table, mock_get_sns):
        mock_table = MagicMock()
        mock_table.query.return_value = {
            "Items": [
                {
                    "appointmentId": "a1",
                    "doctorId": "DOC01",
                    "date": "2026-12-20",
                    "slot": "09:00",
                    "patientName": "Nguyen Van A",
                    "status": "CONFIRMED",
                },
                {
                    "appointmentId": "a2",
                    "doctorId": "DOC01",
                    "date": "2026-12-20",
                    "slot": "10:00",
                    "patientName": "Tran Thi B",
                    "status": "CANCELLED",
                },
            ]
        }
        mock_get_table.return_value = mock_table
        mock_sns = MagicMock()
        mock_get_sns.return_value = mock_sns

        result = reminder.lambda_handler({"date": "2026-12-20"}, None)
        self.assertEqual(result["sent"], 1)
        mock_sns.publish.assert_called_once()


if __name__ == "__main__":
    unittest.main()
