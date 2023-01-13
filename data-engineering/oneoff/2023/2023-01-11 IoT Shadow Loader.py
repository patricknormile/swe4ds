# Databricks notebook source
import argparse
import json
import logging
import boto3

from pyspark.sql import SparkSession

logging.basicConfig(level='INFO')
logger = logging.getLogger()


def get_things(session) -> [str]:
    # Set up an IoT Client
    client = session.client('iot')
    next_token = ''
    things = []
    # loop until nextToken is none (indicating no more results)
    while next_token is not None:
        response = client.list_things(
            nextToken=next_token,
            maxResults=250,
            thingTypeName='gateway-v2',
        )

        for t in response.get('things', []):
            things.append(t.get('thingName', None))

        next_token = response.get('nextToken', None)
        if next_token is None:
            break
        logger.debug(f"Next token: {next_token}, len: {len(response.get('things'))}")

    return things


def map_shadows(thing_id, access_key_id, secret_key, session_token):
    session = boto3.session.Session(aws_access_key_id=access_key_id, aws_secret_access_key=secret_key, aws_session_token=session_token, region_name='us-east-1')
    client = session.client('iot-data', verify=False)
    thing_shadow_payload = client.get_thing_shadow(thingName=thing_id)
    shadow = json.loads(thing_shadow_payload.get('payload').read())
    shadow = shadow.get('state', {}).get('reported', {})
    # Join thing_id to shadow record
    shadow['thing_id'] = thing_id

    yield shadow

# COMMAND ----------

logger.info(f"Creating AWS boto client")
access_key_id = dbutils.secrets.get(scope="ameredith", key="aws_access_key_id")
secret_key = dbutils.secrets.get(scope="ameredith", key="aws_secret_access_key")

# create an STS client object that represents a live connection to the 
# STS service
my_session = boto3.session.Session(aws_access_key_id=access_key_id, aws_secret_access_key=secret_key, region_name='us-east-1')
sts_client = my_session.client('sts')

# Call the assume_role method of the STSConnection object and pass the role
# ARN and a role session name.
assumed_role_object=sts_client.assume_role(
    RoleArn="arn:aws:iam::478097193663:role/ParsylProductionFullAccess",
    RoleSessionName="AssumeRoleSession1"
)

# From the response that contains the assumed role, get the temporary 
# credentials that can be used to make subsequent API calls
credentials=assumed_role_object['Credentials']

session = boto3.session.Session(aws_access_key_id=credentials['AccessKeyId'], aws_secret_access_key=credentials['SecretAccessKey'], aws_session_token=credentials['SessionToken'], region_name='us-east-1')
things = get_things(session)

thing_rdd = spark.sparkContext.parallelize(things)
shadows_rdd = thing_rdd.flatMap(lambda j: map_shadows(j, credentials['AccessKeyId'], credentials['SecretAccessKey'], credentials['SessionToken']))
shadows_rdd.collect()
df = spark.read.json(shadows_rdd)

df.show(truncate=False)
df.write.mode("overwrite").saveAsTable("aws_device_shadow.device_shadow_snapshot_20230112")


# COMMAND ----------

# MAGIC %sql select * from aws_device_shadow.device_shadow_snapshot_20230112
