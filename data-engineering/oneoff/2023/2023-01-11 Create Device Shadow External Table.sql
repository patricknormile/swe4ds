-- Databricks notebook source
-- MAGIC %scala spark.conf.set("spark.databricks.io.parquet.fastreader.enabled","false")

-- COMMAND ----------

drop table if exists aws_device_shadow.device_shadow_incremental;
create table aws_device_shadow.device_shadow_incremental
using parquet
location 's3://device-shadow.pipeline.data.parsyl.com/device-shadow/';
msck repair table aws_device_shadow.device_shadow_incremental;

-- COMMAND ----------

select * from aws_device_shadow.device_shadow_incremental;
