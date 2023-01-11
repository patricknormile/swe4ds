---
title: "Device Shadow"
date: 2023-01-11T10:47:18-07:00
---

Parsyl gateways periodically send a small packet of data to AWS IoT known as a
device shadow. This data contains hardware and firmware versions, information
about connectivity, and location data. This document describes the flow that we
use to ingest this data into Databricks.

### Cross-Account Messaging

The device shadow data publishes events on an IoT MQTT topic owned by the
backend account. A forwarding rule publishes these messages to an SNS topic in a
corresponding region in the data account. A single SQS queue in `us-east-1`
subscribes to all of the regional SNS topics to collate global messages into a
single location.

***Messaging Infrastructure***

![Diagram of the messaging infrastructure for device shadows](/images/data-eng-pipelines-device-shadow-iot-messaging.png)

The following diagram illustrates the permissions necessary to enable this
messaging.

***Messaging Permissions***

![Diagram of the IAM permissions used for cross-account messaging](/images/data-eng-pipelines-device-shadow-iot-iam.png)


### Data Pipeline

Once the messages are in an SQS queue in the data account, they are consumed by
a [Benthos](https://benthos.dev/) pipeline running on an EC2 instance. This
pipeline consumes messages from SQS, buffers them into an SQLite database, and
periodically writes batches to [an S3
bucket](https://s3.console.aws.amazon.com/s3/buckets/device-shadow.pipeline.data.parsyl.com?region=us-east-1)
as parquet files in a `(year, month)` partitioned Parquet table that was created
by [this notebook](#todo).

We then have a DBT model that merges incremental updates into a new silver
table.
