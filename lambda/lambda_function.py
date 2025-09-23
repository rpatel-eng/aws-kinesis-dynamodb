import os
import json
import base64
import boto3
import logging
import time
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Table name is read from an environment variable for flexibility in different environments
TABLE_NAME = os.environ.get("DDB_TABLE", "IoTSensorData")

# Initialize DynamoDB resource (Lambda runtime provides AWS credentials)
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    records = event.get("Records", [])
    if not records:
        logger.warning("No records found in the event.")
        return {"status": "no_records"}

    for record in records:
        try:
            # Decode Kinesis payload (base64)
            kinesis_data = record.get("kinesis", {}).get("data")
            if not kinesis_data:
                logger.warning("Record missing kinesis.data - skipping")
                continue

            payload_bytes = base64.b64decode(kinesis_data)
            payload_text = payload_bytes.decode("utf-8")
            logger.info(f"Decoded payload: {payload_text}")

            # Parse JSON
            data = json.loads(payload_text)

            sensor_name = data.get("iotName", "UnknownSensor")
            iot_value = data.get("iotValue")
            if iot_value is None:
                logger.warning("Missing iotValue in payload, skipping insert")
                continue

            # Use approximateArrivalTimestamp from Kinesis if available, otherwise use current time
            arrival_ts = record.get("kinesis", {}).get("approximateArrivalTimestamp")
            if arrival_ts is None:
                arrival_ts = int(time.time())
            else:
                # approximateArrivalTimestamp is float seconds -> convert to int
                arrival_ts = int(float(arrival_ts))

            # Anomaly detection (business rule can be adapted)
            anomaly_flag = False
            try:
                # ensure numeric
                numeric_value = int(iot_value)
                if numeric_value < 10 or numeric_value > 100:
                    anomaly_flag = True
                    logger.warning(f"Anomaly detected for {sensor_name}: {numeric_value}")
            except (ValueError, TypeError):
                logger.warning(f"Non-numeric iotValue received: {iot_value}")

            # Prepare item
            item = {
                "iotName": sensor_name,
                "timestamp": arrival_ts,
                "iotValue": int(iot_value) if isinstance(iot_value, (int, float, str)) and str(iot_value).isdigit() else iot_value,
                "anomalyFlag": anomaly_flag
            }

            # Insert into DynamoDB
            try:
                response = table.put_item(Item=item)
                logger.info(f"Inserted item into DynamoDB: {item}")
            except ClientError as c_err:
                logger.error(f"DynamoDB ClientError: {c_err.response.get('Error', {}).get('Message')}")
            except Exception as e:
                logger.exception(f"Unexpected error while writing to DynamoDB: {e}")

        except Exception as e:
            logger.exception(f"Error processing record: {e}")

if __name__ == '__main__':
    # Local test run (does not execute in Lambda)
    sample_event = {
        "Records": [
            {
                "kinesis": {
                    "data": base64.b64encode(json.dumps({"iotName": "DemoSensor", "iotValue": 15}).encode()).decode(),
                    "approximateArrivalTimestamp": time.time()
                }
            }
        ]
    }
    print(lambda_handler(sample_event, None))
