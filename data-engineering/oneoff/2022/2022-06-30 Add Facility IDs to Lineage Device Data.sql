-- Databricks notebook source
-- MAGIC %python
-- MAGIC 
-- MAGIC spark.read.\
-- MAGIC     format("csv").\
-- MAGIC     option("header", "true").\
-- MAGIC     load("dbfs:/FileStore/shared_uploads/ameredith@parsyl.com/lineage_facility_id_mapping.csv").\
-- MAGIC     createOrReplaceTempView("lineage_facility_id_mapping")

-- COMMAND ----------

select * from lineage_facility_id_mapping limit 10

-- COMMAND ----------

select * from prod_bronze.lineage_device_data limit 10

-- COMMAND ----------

create table prod_bronze.lineage_device_data_new (
  facility_id string,
  source_id string,
  label string,
  temperature float,
  recorded_at timestamp,
  metadata string
);

-- COMMAND ----------

with deduplicated_mappings as (
  select distinct
    facility_id,
    Facility as facility_name
  from lineage_facility_id_mapping
)
insert into prod_bronze.lineage_device_data_new (facility_id, source_id, label, temperature, recorded_at, metadata)
select
  dm.facility_id,
  old.source_id,
  old.label,
  old.temperature,
  old.time,
  old.metadata
from
  prod_bronze.lineage_device_data as old
  inner join deduplicated_mappings as dm on old.facility_name = dm.facility_name

-- COMMAND ----------

create table prod_bronze.lineage_device_data (
  facility_id string,
  source_id string,
  label string,
  temperature float,
  recorded_at timestamp,
  metadata string
);

-- COMMAND ----------

insert into prod_bronze.lineage_device_data (facility_id, source_id, label, temperature, recorded_at, metadata)
select facility_id, source_id, label, temperature, recorded_at, metadata from prod_bronze.lineage_device_data_new;

-- COMMAND ----------

select * from prod_bronze.lineage_device_data limit 10

-- COMMAND ----------

drop table prod_bronze.lineage_device_data_new
