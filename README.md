# AWS Kinesis → Lambda → DynamoDB Streaming Architecture

## Project: Real-time IoT Data Streaming with AWS Kinesis, Lamdba, and DynamoDB.

## Project Description
This project demonstrates a **serverless streaming data pipeline** using **Amazon Kinesis Data Streams**, **AWS Lambda**, and **Amazon DynamoDB**.
It simulates IoT device data ingestion, anomaly detection, and persistence into a NoSQL database for real-time analytics.

---

## 📖 Overview

Organizations working with IoT devices or edge sensors often need to **process and analyze high-volume, real-time data**.
This project implements an **event-driven architecture** that ingests streaming data, processes it on the fly, and stores it in a scalable NoSQL store.

This architecture is designed to handle streaming data ingestion, transformation, anomaly detection, and persistence with minimal operational overhead.
---

**Key Features:**
- 📥 Real-time IoT data ingestion via **Amazon Kinesis Data Streams**
- ⚡ Event-driven processing with **AWS Lambda**
- 🗄️  Flexible NoSQL persistence with **Amazon DynamoDB**
- 📊 Observability via **Amazon CloudWatch**
- 🔒 Secure access with **IAM Roles & Policies**
- 🧪 Data simulation script for testing the pipeline

## Repository layout

```
aws-kinesis-dynamodb-project-full/
├── lambda/
│   └── lambda_function.py
├── cloudformation/
│   └── dynamodb_table.yaml
├── scripts/
│   └── send_iot_data.py
├── docs/
│   └── architecture.txt
├── images/
│   └── README_IMAGES.txt
├── .github/workflows/
│   └── ci.yml
├── README.md
└── .gitignore
```

## Architecture Overview

![AWS WordPress Architecture](images/aws_iot_streaming_architecture.png)

### Diagram (Text Representation)
```text
                          +----------------------+
                          |   IoT Devices /      |
                          |   Simulated Sensors  |
                          +----------+-----------+
                                     |
                                     v
                          +----------------------+
                          |  Amazon Kinesis      |
                          |  Data Streams        |
                          +----------+-----------+
                                     |
                                     v
                          +----------------------+
                          |  AWS Lambda          |
                          |  - Decode & parse    |
                          |  - Anomaly detection |
                          |  - Store in DynamoDB |
                          +----------+-----------+
                                     |
                  +------------------+------------------+
                  |                                     |
                  v                                     v
      +----------------------+             +----------------------+
      |  Amazon DynamoDB     |             |  Amazon CloudWatch   |
      |  NoSQL Data Storage  |             |  Metrics & Logs      |
      +----------------------+             +----------------------+
```

## DynamoDB Schema
- Table Name: `IoTSensorData`
- Partition Key: `iotName` (String)
- Sort Key: `timestamp` (Number)
- Attributes:
  - `iotName` (string)
  - `timestamp` (number)
  - `iotValue` (number)
  - `anomalyFlag` (boolean)

## Quickstart / Deployment Notes
1. Create DynamoDB table from `cloudformation/dynamodb_table.yaml` (CloudFormation or Console).
2. Create or update a Lambda function using `lambda/lambda_function.py`.
   - Set environment variable `DDB_TABLE` to `IoTSensorData` (or change as needed).
   - Attach an execution role that allows: Kinesis read, CloudWatch logs, and DynamoDB putItem.
3. Create a Kinesis data stream (e.g. `iot-data-stream`) in the same region and add it as a trigger for the Lambda.
4. Use `scripts/send_iot_data.py` to push test records to the Kinesis stream.
5. Monitor Lambda logs in CloudWatch and inspect items in DynamoDB.

## Notes
- This repository is intentionally self-contained and ready to be adapted to CI/CD or IaC tooling.
- Do **not** commit AWS credentials into the repo. Use IAM roles, profiles, or environment variables.
