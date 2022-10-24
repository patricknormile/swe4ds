-- Databricks notebook source
show tables in prod_bronze like 'device_upload_*'

-- COMMAND ----------

-- Drop the old copies of the unreplicated tables
drop table prod_bronze.device_upload_tmp__history;
drop table prod_bronze.device_ping_tmp__history;

-- COMMAND ----------

-- MAGIC %scala
-- MAGIC 
-- MAGIC spark.conf.set("spark.databricks.delta.alterTable.rename.enabledOnAWS", true)

-- COMMAND ----------

-- Rename and deprecate the unpartitioned history tables.
alter table prod_bronze.device_upload__history rename to prod_bronze.device_upload__history__unpartititoned;
alter table prod_bronze.device_upload__history__unpartititoned set tblproperties ('comment' = 'Replica of unpartitioned device_upload table in Postgres.', 'is_deprecated' = true, 'deprecated_at' = '2022-10-07', 'see_also' = 'prod_silver.device_upload');

alter table prod_bronze.device_ping__history rename to prod_bronze.device_ping__history__unpartititoned;
alter table prod_bronze.device_ping__history__unpartititoned set tblproperties ('comment' = 'Replica of unpartitioned device_ping table in Postgres.', 'is_deprecated' = true, 'deprecated_at' = '2022-10-07', 'see_also' = 'prod_silver.device_ping');
