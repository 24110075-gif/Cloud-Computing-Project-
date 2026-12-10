import os
import boto3


def get_table():
    """Return the DynamoDB Table resource configured by TABLE_NAME."""
    table_name = os.environ["TABLE_NAME"]
    dynamodb = boto3.resource("dynamodb")
    return dynamodb.Table(table_name)


def get_dynamodb_client():
    """Return a low-level DynamoDB client for transactions and health checks."""
    return boto3.client("dynamodb")


def get_sns_client():
    """Return an SNS client for sending simulated booking notifications."""
    return boto3.client("sns")
