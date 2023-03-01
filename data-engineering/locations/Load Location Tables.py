# Databricks notebook source
# MAGIC %md
# MAGIC # Load Location Sources
# MAGIC 
# MAGIC This notebook loads the source data that ultimately populates a conformed `location` dimension. It is designed to only be run when a new source is added (e.g. a file with new region boundaries). The location reference data comes from an S3 bucket named `location-data.data.parsyl.com`, and it is processed and placed in intermediate tables within the `etl_geolocation` schema, which serves as a persistent staging area.
# MAGIC 
# MAGIC These tables are then ingested into the raw vault using dbt, and the conformed location dimension and geospatial indexes are created downstream. The end-to-end geospatial ingestion process is [documented in Notion](https://www.notion.so/parsylhq/Geospatial-Data-fdd7df5b390d4c3bac18e20b604ea56f).

# COMMAND ----------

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
# MAGIC   iso_3116_1_alpha_3 string not null
# MAGIC   ,iso_3116_1_alpha_2 string not null
# MAGIC   ,name string
# MAGIC   ,geometry string
# MAGIC   ,primary key (iso_3116_1_alpha_3)
# MAGIC );
# MAGIC 
# MAGIC insert into ${parsyl.target_catalog}.etl_geolocation.country (
# MAGIC   iso_3116_1_alpha_3
# MAGIC   ,iso_3116_1_alpha_2
# MAGIC   ,name
# MAGIC   ,geometry
# MAGIC )
# MAGIC select
# MAGIC   c.iso_a3 as iso_3116_1_alpha_2
# MAGIC   ,coalesce(rc.alpha_2_code, 'Unknown') as iso_3116_1_alpha_2
# MAGIC   ,c.name
# MAGIC   ,c.geometry
# MAGIC from
# MAGIC   country_json c
# MAGIC   left outer join parsyl.reference.country as rc on c.iso_a3 = rc.alpha_3_code

# COMMAND ----------

# MAGIC %md
# MAGIC ### Import Region Data

# COMMAND ----------

# MAGIC %sql
# MAGIC create table ${parsyl.target_catalog}.etl_geolocation.iso3166_2
# MAGIC (
# MAGIC   iso_3116_1_alpha_2 string
# MAGIC   ,subdivision_name string
# MAGIC   ,iso_3116_2 string
# MAGIC )
# MAGIC using csv
# MAGIC options ('header' = 'true')
# MAGIC location 's3://location-data.data.parsyl.com/raw/ip2location-iso3166-2/ip2location-iso3166-2.csv.gz'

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
# MAGIC create or replace table ${parsyl.target_catalog}.etl_geolocation.region (
# MAGIC   iso_3116_2 string not null
# MAGIC   ,iso_3116_1_alpha_3 string
# MAGIC   ,name string not null
# MAGIC   ,geometry string
# MAGIC   ,primary key (iso_3116_2)
# MAGIC   ,foreign key (iso_3116_1_alpha_3) references ${parsyl.target_catalog}.etl_geolocation.country (iso_3116_1_alpha_3)
# MAGIC );
# MAGIC 
# MAGIC with
# MAGIC region_us as (
# MAGIC   select
# MAGIC     case
# MAGIC       when name = 'Puerto Rico' then 'US-PR'
# MAGIC       else coalesce(iso3166_2.iso_3116_2, 'Unknown')
# MAGIC     end as iso_3116_2
# MAGIC     ,'USA' as iso_3116_1_alpha_3
# MAGIC     ,name
# MAGIC     ,geometry
# MAGIC   from
# MAGIC     region_us_json as r
# MAGIC     left outer join ${parsyl.target_catalog}.etl_geolocation.iso3166_2 on
# MAGIC         r.name = iso3166_2.subdivision_name
# MAGIC         and iso3166_2.iso_3116_1_alpha_2 = 'US'
# MAGIC )
# MAGIC ,region_all as (
# MAGIC   select * from region_us
# MAGIC )
# MAGIC 
# MAGIC insert into ${parsyl.target_catalog}.etl_geolocation.region
# MAGIC select * from region_all

# COMMAND ----------

# MAGIC %md ## Load Subdivision Data

# COMMAND ----------

# MAGIC %fs cp s3://location-data.data.parsyl.com/raw/counties-us.json.gz /tmp/etl_geolocation-counties-us.json.gz

# COMMAND ----------

temp_tbl_from_featurecollection('/dbfs/tmp/etl_geolocation-counties-us.json.gz', 'subdivision_us_json', {
    'GEO_ID': 'geo_id',
    'NAME': 'name',
    'STATE': 'state_id',
    'COUNTY': 'county_id'
})

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace table ${parsyl.target_catalog}.etl_geolocation.subdivision (
# MAGIC   subdivision_id string not null comment 'Not standardized. Typically a hash of the parent ISO 3116-2 code and the subdivision name. If a national standard is used, that identifier should be used instead.'
# MAGIC   ,iso_3116_2 string not null
# MAGIC   ,name string not null
# MAGIC   ,geometry string
# MAGIC   ,primary key (subdivision_id)
# MAGIC   ,foreign key (iso_3116_2) references ${parsyl.target_catalog}.etl_geolocation.region (iso_3116_2)
# MAGIC );
# MAGIC 
# MAGIC with
# MAGIC subdivision_us as (
# MAGIC   select
# MAGIC     s.geo_id as subdivision_id
# MAGIC     ,r.iso_3116_2
# MAGIC     ,s.name
# MAGIC     ,s.geometry
# MAGIC   from
# MAGIC     subdivision_us_json as s
# MAGIC     left outer join region_us_json r_orig using (state_id)
# MAGIC     left outer join ${parsyl.target_catalog}.etl_geolocation.region as r on
# MAGIC       r_orig.name = r.name
# MAGIC       and r.iso_3116_1_alpha_3 = 'USA'  
# MAGIC )
# MAGIC 
# MAGIC ,subdivision_all as (
# MAGIC   select * from subdivision_us
# MAGIC )
# MAGIC 
# MAGIC insert into ${parsyl.target_catalog}.etl_geolocation.subdivision
# MAGIC select * from subdivision_all

# COMMAND ----------

# MAGIC %sql
# MAGIC drop table if exists ${parsyl.target_catalog}.etl_geolocation.iso3166_2;
