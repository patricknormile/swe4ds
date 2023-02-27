# Databricks notebook source
dbutils.widgets.dropdown('Target Catalog','parsyl_dev',['parsyl','parsyl_dev'])
target_catalog = dbutils.widgets.get('Target Catalog')

spark.conf.set('parsyl.target_catalog', target_catalog)

# COMMAND ----------

# MAGIC %sql
# MAGIC create schema if not exists ${parsyl.target_catalog}.etl_geolocation;
# MAGIC alter schema ${parsyl.target_catalog}.etl_geolocation owner to `Data Engineering`;

# COMMAND ----------

import json
import pandas as pd
import gzip

# COMMAND ----------

def temp_tbl_from_featurecollection(filename, tmp_tbl_name, properties):
    # Initialize the columns that we will use to create a dataframe.
    cols = {'geometry': []}
    for col_name in properties.values():
        cols[col_name] = []
    
    with gzip.open(filename, 'r') as file:
        contents = json.load(file)
        features = contents['features']
        for feature in features:
            cols['geometry'].append(json.dumps(feature['geometry']))
            for src_name, col_name in properties.items():
                col = cols[col_name]
                col.append(feature['properties'][src_name])

    df_pandas = pd.DataFrame(cols)
    df = spark.createDataFrame(df_pandas)
    df.createOrReplaceTempView(tmp_tbl_name)

# COMMAND ----------

# MAGIC %md
# MAGIC ### Import Country Data
# MAGIC 
# MAGIC Load the data file with country boundary definitions from an S3 [external location](https://docs.databricks.com/data-governance/unity-catalog/manage-external-locations-and-credentials.html). We load the file into a dbfs directory, parse it as JSON, then create a Spark dataframe from the records in the object. The file is structured as a single GeoJSON FeatureCollection object, so we cannot load it with Spark directly.

# COMMAND ----------

# MAGIC %fs cp s3://location-data.data.parsyl.com/raw/countries.json.gz /tmp/etl_geolocation-countries.json.gz

# COMMAND ----------

temp_tbl_from_featurecollection('/dbfs/tmp/etl_geolocation-countries.json.gz', 'country_json', {
    'ADMIN': 'name',
    'ISO_A3': 'iso_a3',
})

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace table ${parsyl.target_catalog}.etl_geolocation.country (
# MAGIC   iso_a3 string not null
# MAGIC   ,name string
# MAGIC   ,geometry string
# MAGIC   ,primary key (iso_a3)
# MAGIC );
# MAGIC 
# MAGIC insert into ${parsyl.target_catalog}.etl_geolocation.country (
# MAGIC   iso_a3
# MAGIC   ,name
# MAGIC   ,geometry
# MAGIC )
# MAGIC select
# MAGIC   iso_a3
# MAGIC   ,name
# MAGIC   ,geometry
# MAGIC from country_json;

# COMMAND ----------

# MAGIC %md
# MAGIC ### Import Region Data

# COMMAND ----------

# MAGIC %fs cp s3://location-data.data.parsyl.com/raw/regions-us.json.gz /tmp/etl_geolocation-regions-us.json.gz

# COMMAND ----------

temp_tbl_from_featurecollection('/dbfs/tmp/etl_geolocation-regions-us.json.gz', 'region_us_json', {
    'NAME': 'name',
    'STATE': 'state_id',
    'GEO_ID': 'geo_id',
})

# COMMAND ----------

# MAGIC %md Other regions can be loaded into separate intermediate tables here.

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace table ${parsyl.target_catalog}.etl_geolocation.region_us (
# MAGIC   geo_id string not null
# MAGIC   ,state_id string not null
# MAGIC   ,name string not null
# MAGIC   ,geometry string
# MAGIC   ,iso_a3 string not null generated always as ('USA')
# MAGIC   ,primary key (geo_id)
# MAGIC   ,foreign key (iso_a3) references ${parsyl.target_catalog}.etl_geolocation.country (iso_a3)
# MAGIC );
# MAGIC 
# MAGIC insert into ${parsyl.target_catalog}.etl_geolocation.region_us (
# MAGIC   geo_id
# MAGIC   ,state_id
# MAGIC   ,name
# MAGIC   ,geometry
# MAGIC )
# MAGIC select
# MAGIC   geo_id
# MAGIC   ,state_id
# MAGIC   ,name
# MAGIC   ,geometry
# MAGIC from
# MAGIC   region_us_json

# COMMAND ----------

# MAGIC %sql select * from ${parsyl.target_catalog}.etl_geolocation.region_us

# COMMAND ----------

# MAGIC %md ## Load Subdivision Data

# COMMAND ----------

# MAGIC %fs cp s3://location-data.data.parsyl.com/raw/counties-us.json.gz /tmp/etl_geolocation-counties-us.json.gz

# COMMAND ----------

temp_tbl_from_featurecollection('/dbfs/tmp/etl_geolocation-counties-us.json.gz', 'county_us_json', {
    'GEO_ID': 'geo_id',
    'NAME': 'name',
    'STATE': 'state_id',
    'COUNTY': 'county_id'
})

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace table ${parsyl.target_catalog}.etl_geolocation.county_us (
# MAGIC   geo_id string not null
# MAGIC   ,state_id string not null
# MAGIC   ,state_geo_id string generated always as ('0400000US' || state_id)
# MAGIC   ,county_id string not null
# MAGIC   ,name string not null
# MAGIC   ,geometry string
# MAGIC   ,primary key (geo_id)
# MAGIC   ,foreign key (state_geo_id) references ${parsyl.target_catalog}.etl_geolocation.region_us (geo_id)
# MAGIC );
# MAGIC 
# MAGIC insert into ${parsyl.target_catalog}.etl_geolocation.county_us (
# MAGIC   geo_id
# MAGIC   ,state_id
# MAGIC   ,county_id
# MAGIC   ,name
# MAGIC   ,geometry
# MAGIC )
# MAGIC select
# MAGIC   geo_id
# MAGIC   ,state_id
# MAGIC   ,county_id
# MAGIC   ,name
# MAGIC   ,geometry
# MAGIC from
# MAGIC   county_us_json

# COMMAND ----------

# MAGIC %md
# MAGIC ### Set up SQL schema
# MAGIC 
# MAGIC Create the schema and tables for the raw and business vault tables and the location index.

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace table ${parsyl.target_catalog}.business_vault.hub_locality (
# MAGIC   locality_hk bigint
# MAGIC   ,load_dts timestamp
# MAGIC   ,source string
# MAGIC   ,level_name string
# MAGIC   ,row_hk bigint
# MAGIC   ,primary key (locality_hk)
# MAGIC );

# COMMAND ----------

# MAGIC %sql
# MAGIC create table if not exists ${parsyl.target_catalog}.etl.idx_h3_r8 (
# MAGIC   h3_idx_8 bigint
# MAGIC   ,locality_hk bigint
# MAGIC   ,primary key (h3_idx_8)
# MAGIC   ,foreign key (locality_hk) references ${parsyl.target_catalog}.business_vault.hub_locality (locality_hk)
# MAGIC );

# COMMAND ----------

# MAGIC %md
# MAGIC ### Load External Tables
