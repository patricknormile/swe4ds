# Databricks notebook source
# MAGIC %md
# MAGIC This notebook fetches all metric data from the Lineage ndustrial GQL API, along with information about each of the facilities in which the devices monitoring the temperature reside.
# MAGIC 
# MAGIC ### Description:
# MAGIC 
# MAGIC Lineage gave us access to a GraphQL API that allows us to fetch metrics by the device that performed a reading and the gateway that received it. They also provided a spreadsheet containing `(facility, gateway, device)` so that we can  fetch the data. We first get all of the information about the facilities in the spreadsheet and write that to a `lineage_facility` table, then we iterate through all of the devices that they provided and write out a temporary table for each. Finally, once we have ingested all results, we union these temporary tables together and write the results as `lineage_device_data`.

# COMMAND ----------

import requests
import json
import pandas as pd
import dateutil

# COMMAND ----------

target_schema="prod_bronze"
api_token = 'REPLACE_ME'

query_fetch_facilities = """query Facilities {
  facilities {
    nodes {
      id
      name
      type
      wms
      slug
      latitude
      longitude
      state
      city
      address
      zip
      nSightActive
      nSight2Active
      commodity
      timezoneName
    }
  }
}
"""

query_fetch_metrics = """query MetricData(
  $sourceId: String!,
  $label: String!,
  $first: Int,
  $after: Cursor,
) {
  metricData(sourceId: $sourceId, label: $label, first: $first, after: $after) {
    nodes {
      data
      time
      metadata
      nodeId
    }
  }
}

"""

# COMMAND ----------

def gql_req(query, variables={}):
    r = requests.post(gql_url, json={'query': query, 'variables': variables}, headers={
        "Cookie": f"appSession={api_token}",
    })
    json_data = json.loads(r.text)
    return json_data['data']

def fetch_facilities():
    res = gql_req(query_fetch_facilities)
    return res['facilities']['nodes']

def fetch_metrics(source_id, label):
    batch_size = 10000
    rows = []
    after = None

    while True:
        print(f"Fetching metrics for ({source_id}, {label}) w/ cursor: {after}")
        res = gql_req(query_fetch_metrics, {
            'sourceId': source_id,
            'label': label,
            'first': batch_size,
            'after': after,
        })
        metrics = res['metricData']['nodes']
        rows = rows + metrics
        if len(metrics) < batch_size:
            break
        else:
            after = metrics[-1]['nodeId']

    return rows

# COMMAND ----------

# MAGIC %md
# MAGIC First, we fetch all facilities and write them to the `lineage_facility` table, overwriting the previous table if it exists.

# COMMAND ----------

facilities = fetch_facilities()
facilities_df = spark.createDataFrame(facilities)
facilities_df.\
    write.\
    mode("overwrite").\
    saveAsTable(f"{target_schema}.lineage_facility")

# COMMAND ----------

# MAGIC %md
# MAGIC Now we create the target table if it does not already exist. Since we may need to run multiple times, we will want to deduplicate based on the results we have already ingested.

# COMMAND ----------

spark.sql(f"""
create table if not exists {target_schema}.lineage_device_data (
  facility_name string,
  source_id string,
  label string,
  temperature float,
  time timestamp,
  metadata string
)
""")

# COMMAND ----------

# MAGIC %md
# MAGIC Next, we read the values from the spreadsheet provided by nsight and lineage.

# COMMAND ----------

deployment_df = spark.read.format('csv').option('header', 'true').load('dbfs:/FileStore/shared_uploads/ameredith@parsyl.com/lineage_monnit_deployment.csv')
deployment_df.createOrReplaceTempView("lineage_monnit_deployment")
deployment_rows = spark.sql(f"""
with ingested_device as (
    select distinct source_id, label
    from {target_schema}.lineage_device_data
)
select
    lmd.*
from
    lineage_monnit_deployment as lmd
where not exists (
    select 1
    from ingested_device as id
    where
        id.label = lmd.label
        and id.source_id = lmd.source_id
)
""").collect()

# COMMAND ----------

def coerce_float(x):
    if type(x) is str:
        if x == '':
            return float(0)
        return float(x)
    return x

def get_and_save_readings(facility_name, source_id, label):
    metrics = fetch_metrics(source_id, label)
    if len(metrics) == 0:
        return
    # Convert to Pandas dataframe before converting to a Spark dataframe
    # because Pandas is better about inferring types than Spark is.
    metrics_df = pd.DataFrame(metrics)
    metrics_df['facility_name'] = facility_name
    metrics_df['source_id'] = source_id
    metrics_df['label'] = label
    metrics_df['temperature'] = metrics_df['data'].map(coerce_float).astype('float32')
    metrics_df = metrics_df.drop(['data', 'nodeId'], 1)
    metrics_df['time'] = pd.to_datetime(metrics_df['time'])
    metrics_df['metadata'] = metrics_df['metadata'].apply(lambda m: json.dumps(m))
    
    batch_df = spark.createDataFrame(metrics_df)
    batch_df.write.mode("append").format("delta").saveAsTable(f"{target_schema}.lineage_device_data")

# COMMAND ----------

for row in deployment_rows:
    get_and_save_readings(row['facility_name'], row['source_id'], row['label'])

# COMMAND ----------

spark.sql(f"optimize {target_schema}.lineage_device_data")
spark.sql(f"vacuum {target_schema}.lineage_device_data")
