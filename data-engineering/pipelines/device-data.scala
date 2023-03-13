// Databricks notebook source
// MAGIC %md
// MAGIC
// MAGIC # Device Data Pipeline
// MAGIC
// MAGIC This pipeline reads the decoded device data written to a Kinesis stream then applies a schema and some minimal enrichment before streaming it into a delta table.
// MAGIC
// MAGIC ## Filtering:
// MAGIC
// MAGIC _None_
// MAGIC
// MAGIC ## Enrichment:
// MAGIC
// MAGIC - Add a `pk` column, which is a surrogate primary key derived from `(device_id, type, time)`.
// MAGIC - Add a `year_month` column, and use it to partition the incoming data.
// MAGIC - Add an `ingested_at` column with the current timestamp, which can be used to incrementally process derived tables.

// COMMAND ----------

import org.apache.spark.sql.types.{StructType, IntegerType, ByteType, ShortType, LongType, DoubleType, StringType, BooleanType}

val kinesisStreamName = "device-data"
val kinesisRegion = "us-east-1"

val tableCatalog = "parsyl"
val tableSchema = "device_data"
val tableName = "device_data_staging"
val checkpointLocation = s"dbfs:/checkpoints/$tableSchema/parsyl/$tableName-$kinesisStreamName/"

// The schema is based on the Record struct in https://github.com/parsyl/parqifi/blob/master/parquet/v4/record.go
val schema = new StructType()
  .add("battery", ShortType, true)
  .add("ble_advert_count", LongType, true)
  .add("ble_count", LongType, true)
  .add("ble_time", LongType, true)
  .add("button_pressed", BooleanType, true)
  .add("course", DoubleType, true)
  .add("current_uptime", LongType, true)
  .add("device_id", StringType, false)
  .add("elevation", DoubleType, true)
  .add("fail_safe_current_temperature", DoubleType, true)
  .add("failsafe_threshold", DoubleType, true)
  .add("flash_write_count", LongType, true)
  .add("gps_blackout_end_humidity", DoubleType, true)
  .add("gps_blackout_end_temperature", DoubleType, true)
  .add("gps_blackout_max_duration", IntegerType, true)
  .add("gps_blackout_start_humidity", DoubleType, true)
  .add("gps_blackout_start_temperature", DoubleType, true)
  .add("gps_blackout_start_time", LongType, true)
  .add("gps_blackout_temperature_threshold", DoubleType, true)
  .add("gps_fix_request", SmallType, true)
  .add("gps_fix_status", ByteType, true)
  .add("gps_fix_type", ByteType, true)
  .add("gps_heading_accuracy_estimate", DoubleType, true)
  .add("gps_height_above_mean_sea_level", DoubleType, true)
  .add("gps_horizontal_accuracy_estimate", DoubleType, true)
  .add("gps_magnetic_declination_accuracy", DoubleType, true)
  .add("gps_magnetic_declination", DoubleType, true)
  .add("gps_metrics_aux_power_time", LongType, true)
  .add("gps_metrics_cno_of_used_sats_in_successful_fixes", IntegerType, true)
  .add("gps_metrics_cno_of_visible_sats_on_failed_fixes", IntegerType, true)
  .add("gps_metrics_cno_of_visible_sats_on_successful_fixes", IntegerType, true)
  .add("gps_metrics_fix_attempts", ShortType, true)
  .add("gps_metrics_fix_successes", ShortType, true)
  .add("gps_metrics_main_power_time", LongType, true)
  .add("gps_metrics_sats_used_in_successful_fixes", ShortType, true)
  .add("gps_metrics_sats_visible_on_failed_fixes", ShortType, true)
  .add("gps_metrics_sats_visible_on_successful_fixes", IntegerType, true)
  .add("gps_metrics_system_uptime", LongType, true)
  .add("gps_metrics_total_horiz_accuracy_estimate", LongType, true)
  .add("gps_metrics_total_seeking_time", LongType, true)
  .add("gps_metrics_total_tracking_time", LongType, true)
  .add("gps_ned_down_velocity", DoubleType, true)
  .add("gps_ned_east_velocity", DoubleType, true)
  .add("gps_ned_north_velocity", DoubleType, true)
  .add("gps_num_satellites_used_cno_sum", IntegerType, true)
  .add("gps_num_satellites_used", ShortType, true)
  .add("gps_num_satellites_visible_cno_sum", IntegerType, true)
  .add("gps_num_satellites_visible", ShortType, true)
  .add("gps_position_dilution_of_precision", DoubleType, true)
  .add("gps_seeking_time", IntegerType, true)
  .add("gps_speed_accuracy_estimate", DoubleType, true)
  .add("gps_time_accuracy_estimate", LongType, true)
  .add("gps_timestamp", LongType, true)
  .add("gps_tracking_time", IntegerType, true)
  .add("gps_vertical_accuracy_estimate", DoubleType, true)
  .add("heading", DoubleType, true)
  .add("humidity", DoubleType, true)
  .add("latitude", DoubleType, true)
  .add("led_time", LongType, true)
  .add("light_event_timestamp", LongType, true)
  .add("light_event_type", ByteType, true)
  .add("light_reading", DoubleType, true)
  .add("light_readings", LongType, true)
  .add("light_threshold", DoubleType, true)
  .add("location_accuracy", DoubleType, true)
  .add("longitude", DoubleType, true)
  .add("lux", DoubleType, true)
  .add("previous_time", LongType, true)
  .add("previous_uptime", LongType, true)
  .add("profile_id", LongType, false)
  .add("sequence_base", LongType, false)
  .add("sequence_offset", LongType, false)
  .add("shipment_mode", BooleanType, true)
  .add("shipment_reset_user", StringType, true)
  .add("shipment_reset", SmallType, true)
  .add("shipment_switch", BooleanType, true)
  .add("shipment_time", LongType, true)
  .add("shock_avg_above_threshold", DoubleType, true)
  .add("shock_count", LongType, true)
  .add("shock_duration_above_threshold", IntegerType, true)
  .add("shock_duration_threshold", IntegerType, true)
  .add("shock_enabled_time", LongType, true)
  .add("shock_mag_threshold", DoubleType, true)
  .add("shock_peak_magnitude", DoubleType, true)
  .add("shock_time", LongType, true)
  .add("speed", DoubleType, true)
  .add("storage_mode", BooleanType, true)
  .add("switch_to_shipment", BooleanType, true)
  .add("switch_to_storage", BooleanType, true)
  .add("tag", StringType, true)
  .add("temperature_humidity_readings", LongType, true)
  .add("temperature", DoubleType, true)
  .add("time_in_silent_mode", LongType, true)
  .add("time", LongType, false)
  .add("type", ByteType, false)
  .add("upload_time", LongType, true)
  .add("uptime", LongType, true)
  .add("voltage", ShortType, true)

// COMMAND ----------

val kinesis = spark.readStream
  .format("kinesis")
  .option("streamName", kinesisStreamName)
  .option("region", kinesisRegion)
  .option("initialPosition", "TRIM_HORIZON")
  .option("maxFetchDuration", "2m")
  .load()

// COMMAND ----------

import org.apache.spark.sql.functions._

val decoded = kinesis
  .withColumn("record", from_json($"data".cast("string"), schema))
  .select("record.*")
  .withColumn("pk", sha2(concat_ws("-", $"device_id", $"type", $"time"), 256))
  .withColumn("ingested_at", current_timestamp())

// COMMAND ----------

decoded.writeStream
  .format("delta")
  .outputMode("append")
  .option("mergeSchema", "true")
  .option("checkpointLocation", checkpointLocation)
  .toTable(s"$tableCatalog.$tableSchema.$tableName")
