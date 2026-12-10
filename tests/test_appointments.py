import json
import os
import sys
import unittest
from unittest.mock import MagicMock, patch
from botocore.exceptions import ClientError

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../backend/src")))

from handlers import appointments  # noqa: E402


class TestAppointmentsHandler(unittest.TestCase):
    def setUp(self):
        os.environ["TABLE_NAME"] = "clinic-appointments-dev"
        os.environ.pop("SNS_TOPIC_ARN", None)

    @patch("handlers.appointments.get_dynamodb_client")
    def test_create_appointment_success_returns_201(self, mock_get_client):
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client

        event = {
            "requestContext": {"http": {"method": "POST"}},
            "body": json.dumps({
                "doctorId": "DOC01",
                "date": "2026-12-20",
                "slot": "09:00",
                "patientName": "Nguyen Van A",
                "patientPhone": "0900000001",
            }),
        }

        resp = appointments.lambda_handler(event, None)
        self.assertEqual(resp["statusCode"], 201)
        body = json.loads(resp["body"])
        self.assertEqual(body["status"], "CONFIRMED")
        self.assertIn("appointmentId", body)
        mock_client.transact_write_items.assert_called_once()

    @patch("handlers.appointments.get_dynamodb_client")
    def test_create_appointment_double_booking_returns_409(self, mock_get_client):
        mock_client = MagicMock()
        mock_client.transact_write_items.side_effect = ClientError(
            {"Error": {"Code": "TransactionCanceledException", "Message": "ConditionalCheckFailed"}},
            "TransactWriteItems",
        )
        mock_get_client.return_value = mock_client

        event = {
            "requestContext": {"http": {"method": "POST"}},
            "body": json.dumps({
                "doctorId": "DOC01",
                "date": "2026-12-20",
                "slot": "09:00",
                "patientName": "Tran Thi B",
                "patientPhone": "0900000002",
            }),
        }

        resp = appointments.lambda_handler(event, None)
        self.assertEqual(resp["statusCode"], 409)

    def test_create_appointment_missing_fields_returns_400(self):
        event = {
            "requestContext": {"http": {"method": "POST"}},
            "body": json.dumps({"doctorId": "DOC01"}),
        }
        resp = appointments.lambda_handler(event, None)
        self.assertEqual(resp["statusCode"], 400)

    @patch("handlers.appointments.get_dynamodb_client")
    @patch("handlers.appointments.get_table")
    def test_cancel_appointment_success_returns_200(self, mock_get_table, mock_get_client):
        mock_table = MagicMock()
        mock_table.get_item.return_value = {
            "Item": {
                "appointmentId": "appt-123",
                "doctorId": "DOC01",
                "date": "2026-12-20",
                "slot": "09:00",
                "status": "CONFIRMED",
            }
        }
        mock_get_table.return_value = mock_table
        mock_get_client.return_value = MagicMock()

        event = {
            "requestContext": {"http": {"method": "DELETE"}},
            "pathParameters": {"id": "appt-123"},
        }
        resp = appointments.lambda_handler(event, None)
        self.assertEqual(resp["statusCode"], 200)
        self.assertEqual(json.loads(resp["body"])["status"], "CANCELLED")


if __name__ == "__main__":
    unittest.main()
