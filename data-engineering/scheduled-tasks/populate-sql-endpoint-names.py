# Databricks notebook source
import json
import requests
from requests.auth import HTTPBasicAuth
import pandas as pd
from delta.tables import *

# COMMAND ----------

api_token = dbutils.secrets.get(scope="internal", key="admin-token")
instance = dbutils.secrets.get(scope="internal", key="databricks-instance")
url = f"https://{instance}/api/2.0/sql/endpoints"
res = requests.get(url, auth=HTTPBasicAuth('token', api_token))

if not res.ok:
    dbutils.notebook.exit("Could not list endpoints")

endpoints = json.loads(res.content)['endpoints']
df = spark.createDataFrame(endpoints)

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS parsyl.prod_bronze.databricks_sql_endpoint (
# MAGIC   id STRING,
# MAGIC   auto_resume BOOLEAN,
# MAGIC   auto_stop_mins BIGINT,
# MAGIC   channel MAP<STRING,STRING>,
# MAGIC   cluster_size STRING,
# MAGIC   creator_id BIGINT,
# MAGIC   creator_name STRING,
# MAGIC   enable_photon BOOLEAN,
# MAGIC   enable_serverless_compute BOOLEAN,
# MAGIC   jdbc_url STRING,
# MAGIC   max_num_clusters INT,
# MAGIC   min_num_clusters INT,
# MAGIC   name STRING,
# MAGIC   num_active_sessions INT,
# MAGIC   odbc_params MAP<STRING,STRING>,
# MAGIC   `size` STRING,
# MAGIC   spot_instance_policy STRING,
# MAGIC   state STRING,
# MAGIC   tags MAP<STRING,ARRAY<MAP<STRING,STRING>>>,
# MAGIC   health MAP<STRING,STRING>
# MAGIC );

# COMMAND ----------

existing = DeltaTable.forName(spark, "parsyl.prod_bronze.databricks_sql_endpoint")

existing.alias("existing").merge(
    df.alias("updated"),
    "existing.id = updated.id") \
  .whenNotMatchedInsertAll() \
  .whenMatchedUpdateAll() \
  .execute()
