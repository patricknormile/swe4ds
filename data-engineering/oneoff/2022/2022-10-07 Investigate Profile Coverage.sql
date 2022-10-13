-- Databricks notebook source
select
  'bronze_device_data' as source,
  count(distinct device_id) as device_count
from prod_bronze.device_data

union
select
  'bronze_device' as source,
  count(*) as device_count
from prod_bronze.device__history
where __until is null

union
select
  'silver_device_data' as source,
  count(distinct device_id) as device_count
from prod_silver.device_data

union
select
  'silver_device' as source,
  count(*) as device_count
from prod_silver.device

-- COMMAND ----------

-- MAGIC %md
-- MAGIC I validated that the production data lake has essentially the same counts of devices versus devices with profiles. The only difference is that in the data lake, the missing profile id is encoded as `0` whereas in the data stack, it is encoded as `null`.

-- COMMAND ----------

-- MAGIC %md
-- MAGIC After investigation, it appears that these devices missing profile info may be ones that have a decimal representation between the int32 max and uint32 max.

-- COMMAND ----------

-- MAGIC %scala
-- MAGIC 
-- MAGIC import spark.implicits._
-- MAGIC import org.apache.spark.sql.types.{StructType, IntegerType, LongType, FloatType, StringType, BooleanType}
-- MAGIC 
-- MAGIC val jsonStr = """[
-- MAGIC {
-- MAGIC   "type": 0,
-- MAGIC   "time": 1659874125000,
-- MAGIC   "profile_id": 4229677131,
-- MAGIC   "temperature": 3.679999,
-- MAGIC   "sequence_base": 339808176,
-- MAGIC   "sequence_offset": 11
-- MAGIC },
-- MAGIC {
-- MAGIC   "type": 0,
-- MAGIC   "time": 1659874725000,
-- MAGIC   "profile_id": 4229677131,
-- MAGIC   "temperature": 3.62,
-- MAGIC   "sequence_base": 339808176,
-- MAGIC   "sequence_offset": 11
-- MAGIC },
-- MAGIC {
-- MAGIC   "type": 0,
-- MAGIC   "time": 1659875325000,
-- MAGIC   "profile_id": 4229677131,
-- MAGIC   "temperature": 3.679999,
-- MAGIC   "sequence_base": 339808176,
-- MAGIC   "sequence_offset": 11
-- MAGIC },
-- MAGIC {
-- MAGIC   "type": 0,
-- MAGIC   "time": 1659875925000,
-- MAGIC   "profile_id": 4229677131,
-- MAGIC   "temperature": 3.679999,
-- MAGIC   "sequence_base": 339808176,
-- MAGIC   "sequence_offset": 11
-- MAGIC },
-- MAGIC {
-- MAGIC   "type": 0,
-- MAGIC   "time": 1659876525000,
-- MAGIC   "profile_id": 4229677131,
-- MAGIC   "temperature": 3.6500013,
-- MAGIC   "sequence_base": 339808176,
-- MAGIC   "sequence_offset": 11
-- MAGIC },
-- MAGIC {
-- MAGIC   "type": 0,
-- MAGIC   "time": 1659877125000,
-- MAGIC   "profile_id": 4229677131,
-- MAGIC   "temperature": 3.7399983,
-- MAGIC   "sequence_base": 339808176,
-- MAGIC   "sequence_offset": 11
-- MAGIC },
-- MAGIC {
-- MAGIC   "type": 0,
-- MAGIC   "time": 1659877725000,
-- MAGIC   "profile_id": 4229677131,
-- MAGIC   "temperature": 3.7699997,
-- MAGIC   "sequence_base": 339808176,
-- MAGIC   "sequence_offset": 11
-- MAGIC },
-- MAGIC {
-- MAGIC   "type": 0,
-- MAGIC   "time": 1659878325000,
-- MAGIC   "profile_id": 4229677131,
-- MAGIC   "temperature": 3.7699997,
-- MAGIC   "sequence_base": 339808176,
-- MAGIC   "sequence_offset": 11
-- MAGIC },
-- MAGIC {
-- MAGIC   "type": 0,
-- MAGIC   "time": 1659878925000,
-- MAGIC   "profile_id": 4229677131,
-- MAGIC   "temperature": 3.679999,
-- MAGIC   "sequence_base": 339808176,
-- MAGIC   "sequence_offset": 11
-- MAGIC },
-- MAGIC {
-- MAGIC   "type": 0,
-- MAGIC   "time": 1659879525000,
-- MAGIC   "profile_id": 4229677131,
-- MAGIC   "temperature": 3.7100005,
-- MAGIC   "sequence_base": 339808176,
-- MAGIC   "sequence_offset": 11
-- MAGIC },
-- MAGIC {
-- MAGIC   "type": 0,
-- MAGIC   "time": 1659880125000,
-- MAGIC   "profile_id": 4229677131,
-- MAGIC   "temperature": 5.0900006,
-- MAGIC   "sequence_base": 339808176,
-- MAGIC   "sequence_offset": 11
-- MAGIC }
-- MAGIC ]"""
-- MAGIC 
-- MAGIC val schema = new StructType()
-- MAGIC   .add("type", IntegerType, false)
-- MAGIC   .add("time", LongType, false)
-- MAGIC   // When this is IntegerType, we cannot decode profiles whose MSB is `1`
-- MAGIC   .add("profile_id", LongType, false)
-- MAGIC   // We can still ingest rows without upload_time even though it is not nullable.
-- MAGIC   // We should however change this to nullable to match the observation that some
-- MAGIC   // rows do not have upload time.
-- MAGIC   .add("upload_time", LongType, false)
-- MAGIC   .add("sequence_base", IntegerType, false)
-- MAGIC   .add("sequence_offset", IntegerType, false)
-- MAGIC   .add("temperature", FloatType, true)
-- MAGIC 
-- MAGIC val df = spark.read
-- MAGIC   .schema(schema)
-- MAGIC   .json(Seq(jsonStr).toDS)
-- MAGIC 
-- MAGIC df.show()
