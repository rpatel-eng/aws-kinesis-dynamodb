"""Simple IoT data producer to push JSON records to a Kinesis stream."""
import json
import random
import time
import os
import boto3

STREAM_NAME = os.environ.get("KINESIS_STREAM", "iot-data-stream")
REGION = os.environ.get("AWS_REGION", "us-east-1")

client = boto3.client("kinesis", region_name=REGION)

def get_data(iotName, lowVal, highVal):
    return {
        "iotName": iotName,
        "iotValue": random.randint(lowVal, highVal)
    }

if __name__ == '__main__':
    for _ in range(50):
        data = json.dumps(get_data("DemoSensor", 10, 20))
        try:
            client.put_record(StreamName=STREAM_NAME, Data=data, PartitionKey="1")
            print(f"Sent: {data}")
        except Exception as e:
            print(f"Failed to send record: {e}")
        time.sleep(0.2)
