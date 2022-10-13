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
// MAGIC - Add an `event_date` column that is a Date version of the `time` column.
// MAGIC - Add an `event_datetime` column that is a Timestamp version of the `time` column.
// MAGIC - Add a `pk` column, which is a surrogate primary key derived from `(device_id, type, time)`.
// MAGIC - Add a `year_month` column, and use it to partition the incoming data.
// MAGIC - Add an `ingested_at` column with the current timestamp, which can be used to incrementally process derived tables.

// COMMAND ----------

import org.apache.spark.sql.types.{StructType, IntegerType, LongType, FloatType, StringType, BooleanType}

val kinesisStreamName = "device-data"
val kinesisRegion = "us-east-1"

val tableSchema = "prod_bronze"
val tableName = "device_data_staging"
val saveLocation = s"dbfs:/tables/$tableSchema/parsyl/$tableName/"
val checkpointLocation = s"dbfs:/checkpoints/$tableSchema/parsyl/$tableName-$kinesisStreamName/"

// The schema is based on the Record struct in https://github.com/parsyl/parqifi/blob/master/parquet/v4/record.go
val schema = new StructType()
  .add("device_id", StringType, false)
  .add("type", IntegerType, false)
  .add("time", LongType, false)
  .add("profile_id", LongType, false)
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
  .withColumn("event_datetime", to_timestamp(from_unixtime($"time" / 1000)))
  .withColumn("year_month", date_format($"event_datetime", "yyyyMM"))
  .withColumn("ingested_at", current_timestamp())

// COMMAND ----------

decoded.writeStream
  .format("delta")
  .outputMode("append")
  .option("mergeSchema", "true")
  .option("path", saveLocation)
  .option("checkpointLocation", checkpointLocation)
  .start()

// COMMAND ----------

def pathExists(tablePath: String): Boolean = {
  try{
    dbutils.fs.ls(tablePath)
    return true
  } catch {
    case e: java.io.FileNotFoundException => {}
    return false
  }
}

while (!pathExists(saveLocation)) {
  println(s"Waiting for path to exist: $saveLocation")
  Thread.sleep(10*1000)
}
spark.sql(s"CREATE TABLE IF NOT EXISTS `$tableSchema`.`$tableName` USING DELTA LOCATION '$saveLocation'")
