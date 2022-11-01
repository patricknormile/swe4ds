// Databricks notebook source
// MAGIC %md
// MAGIC ### Problem
// MAGIC 
// MAGIC On 2022-10-31, I discovered that the `device_data` table had not received any updates since 2022-10-14, which was (I believe) the last time we performed a full sync from production. The cause was that the `device_data_staging` table still had `profile_id` encoded as an integer rather than a bigint, so the streaming job into that table was continuously failing.
// MAGIC 
// MAGIC ### Solution
// MAGIC 
// MAGIC This notebook takes the JSON files produced by the [devsync program](https://github.com/parsyl/data-eng/blob/main/cmd/devsync/main.go) and loads them into device_data.
// MAGIC 
// MAGIC We also removed the `device_data_staging` table so that it can be recreated from scratch with the correct schema.

// COMMAND ----------

import org.apache.spark.sql.types.{StructType, IntegerType, LongType, FloatType, StringType, BooleanType}

val schema = new StructType()
  .add("device_id", StringType, false)
  .add("type", IntegerType, false)
  .add("time", LongType, false)
  .add("profile_id", LongType, true)
  .add("upload_time", LongType, true)
  .add("company", StringType, true)
  .add("temperature", FloatType, true)
  .add("humidity", FloatType, true)
  .add("shock_avg_above_thresh", FloatType, true)
  .add("shock_dur_above_thresh", IntegerType, true)
  .add("shock_peak_mag", FloatType, true)
  .add("shock_mag_thresh", FloatType, true)
  .add("shock_dur_thresh", IntegerType, true)
  .add("lux", FloatType, true)
  .add("battery", IntegerType, true)
  .add("switch_to_storage", BooleanType, true)
  .add("switch_to_shipment", BooleanType, true)
  .add("button_pressed", BooleanType, true)
  .add("storage_mode", BooleanType, true)
  .add("shipment_mode", BooleanType, true)
  .add("prev_time", IntegerType, true)
  .add("current_uptime", IntegerType, true)
  .add("previous_uptime", IntegerType, true)
  .add("light_event_type", IntegerType, true)
  .add("light_event_time", IntegerType, true)
  .add("light_reading", FloatType, true)
  .add("light_thresh", FloatType, true)
  .add("uptime", IntegerType, true)
  .add("shipment_time", IntegerType, true)
  .add("voltage", IntegerType, true)
  .add("ble_count", IntegerType, true)
  .add("ble_time", IntegerType, true)
  .add("ble_advert_count", IntegerType, true)
  .add("temp_hum_readings", IntegerType, true)
  .add("light_readings", IntegerType, true)
  .add("shock_count", IntegerType, true)
  .add("shock_time", IntegerType, true)
  .add("shock_enabled_time", IntegerType, true)
  .add("led_time", IntegerType, true)
  .add("flash_write_count", IntegerType, true)
  .add("latitude", FloatType, true)
  .add("longitude", FloatType, true)
  .add("elevation", FloatType, true)
  .add("course", FloatType, true)
  .add("heading", FloatType, true)
  .add("speed", FloatType, true)
  .add("location_accuracy", FloatType, true)
  .add("external_temperature", FloatType, true)
  .add("external_humidity", FloatType, true)
  .add("external_dewpoint", FloatType, true)
  .add("external_precipitation", FloatType, true)
  .add("shipment_reset", IntegerType, true)
  .add("shipment_reset_user", StringType, true)
  .add("shipment_switch", BooleanType, true)
  .add("tag", StringType, true)
  .add("sequence_base", IntegerType, false)
  .add("sequence_offset", IntegerType, false)
  .add("time_in_silent_mode", IntegerType, true)
  .add("gps_timestamp", LongType, true)
  .add("gps_time_accuracy_estimate", LongType, true)
  .add("gps_fix_request", IntegerType, true)
  .add("gps_fix_type", IntegerType, true)
  .add("gps_fix_status", IntegerType, true)
  .add("gps_num_satellites_used", IntegerType, true)
  .add("gps_num_satellites_used_cno_sum", IntegerType, true)
  .add("gps_num_satellites_visible", IntegerType, true)
  .add("gps_num_satellites_visible_cno_sum", IntegerType, true)
  .add("gps_seeking_time", IntegerType, true)
  .add("gps_tracking_time", IntegerType, true)
  .add("gps_height_above_mean_sea_level", FloatType, true)
  .add("gps_horizontal_accuracy_estimate", FloatType, true)
  .add("gps_vertical_accuracy_estimate", FloatType, true)
  .add("gps_ned_north_velocity", FloatType, true)
  .add("gps_ned_east_velocity", FloatType, true)
  .add("gps_ned_down_velocity", FloatType, true)
  .add("gps_speed_accuracy_estimate", FloatType, true)
  .add("gps_heading_accuracy_estimate", FloatType, true)
  .add("gps_position_dilution_of_precision", FloatType, true)
  .add("gps_magnetic_declination", FloatType, true)
  .add("gps_magnetic_declination_accuracy", FloatType, true)
  .add("gps_metrics_system_uptime", IntegerType, true)
  .add("gps_metrics_main_power_time", IntegerType, true)
  .add("gps_metrics_aux_power_time", IntegerType, true)
  .add("gps_metrics_total_seeking_time", IntegerType, true)
  .add("gps_metrics_total_tracking_time", IntegerType, true)
  .add("gps_metrics_fix_attempts", IntegerType, true)
  .add("gps_metrics_fix_successes", IntegerType, true)
  .add("gps_metrics_sats_visible_on_failed_fixes", IntegerType, true)
  .add("gps_metrics_cno_of_visible_sats_on_failed_fixes", IntegerType, true)
  .add("gps_metrics_sats_visible_on_successful_fixes", IntegerType, true)
  .add("gps_metrics_cno_of_visible_sats_on_successful_fixes", IntegerType, true)
  .add("gps_metrics_sats_used_in_successful_fixes", IntegerType, true)
  .add("gps_metrics_cno_of_used_sats_in_successful_fixes", IntegerType, true)
  .add("gps_metrics_total_horiz_accuracy_estimate", IntegerType, true)
  .add("fail_safe_current_temperature", FloatType, true)
  .add("fail_safe_threshold", FloatType, true)
  .add("gps_blackout_start_time", LongType, true)
  .add("gps_blackout_start_temperature", FloatType, true)
  .add("gps_blackout_start_humidity", FloatType, true)
  .add("gps_blackout_end_temperature", FloatType, true)
  .add("gps_blackout_end_humidity", FloatType, true)
  .add("gps_blackout_max_duration", IntegerType, true)
  .add("gps_blackout_temperature_threshold", FloatType, true)

// COMMAND ----------

val df = spark.read.schema(schema).json("s3://parsyl-device-data-snapshot-2022-10-31/*.json")

// COMMAND ----------

df.count()

// COMMAND ----------

import org.apache.spark.sql.functions._

val updated = df
  .withColumn("pk", sha2(concat_ws("-", $"device_id", $"type", $"time"), 256))
  .withColumn("event_datetime", to_timestamp(from_unixtime($"time" / 1000)))
  .withColumn("year_month", date_format($"event_datetime", "yyyyMM"))
  .withColumn("ingested_at", current_timestamp())


// COMMAND ----------

updated.write
  .partitionBy("year_month")
  .format("delta")
  .saveAsTable("prod_bronze.device_data_base")

// COMMAND ----------

// MAGIC %sql
// MAGIC create or replace table prod_bronze.device_data
// MAGIC as select * from prod_bronze.device_data_base

// COMMAND ----------

// MAGIC %sql
// MAGIC select count(*) from prod_bronze.device_data

// COMMAND ----------

// MAGIC %sql
// MAGIC drop table prod_bronze.device_data_base

// COMMAND ----------

// I forgot to add partitioning when I replaced the table in Cmd 6.

val input = spark.read.table("prod_bronze.device_data")

input.write.format("delta")
  .mode("overwrite")
  .option("overwriteSchema", "true")
  .partitionBy("year_month")
  .saveAsTable("prod_bronze.device_data")

// COMMAND ----------

// MAGIC %sql
// MAGIC optimize prod_bronze.device_data
