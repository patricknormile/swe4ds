// Databricks notebook source
val catalog = "parsyl"
val schema = "device_data"
val stagingTable = "device_data_staging"
val targetTable = "device_data"

spark.conf.set("parsyl.target_catalog", catalog)
spark.conf.set("parsyl.target_schema", schema)
spark.conf.set("parsyl.target_table", targetTable)

// COMMAND ----------

spark.sql(s"truncate table $catalog.$schema.$stagingTable")

// COMMAND ----------

val versionString = spark.conf.get("spark.databricks.delta.lastCommitVersionInSession")
val truncateVersion = if (versionString == null) 0 else versionString.toInt

if (truncateVersion <= 1) {
  dbutils.notebook.exit("""{"status":"Already at initial version"}""")
}

// COMMAND ----------

import org.apache.spark.sql.functions._

val snapshot = spark.sql(s"select * from $catalog.$schema.$stagingTable version as of ${truncateVersion-1}")
val snapshotRecordCount = snapshot.count()

if (snapshotRecordCount == 0) {
  dbutils.notebook.exit("""{"status":"No new data"}""")
}

val deduplicated = snapshot.dropDuplicates("pk")

// COMMAND ----------

import io.delta.tables._

val target = DeltaTable.forName(spark, s"$catalog.$schema.$targetTable")

def getTargetRecordCount(): Long = spark.sql(s"select count(*) from $catalog.$schema.$targetTable").head().getLong(0)

val prevRecordCount = getTargetRecordCount()

deduplicated.createOrReplaceTempView("staging")

// COMMAND ----------

// MAGIC %sql
// MAGIC merge
// MAGIC   into `${parsyl.target_catalog}`.`${parsyl.target_schema}`.`${parsyl.target_table}` as dst
// MAGIC   using staging as src
// MAGIC     on dst.pk = src.pk
// MAGIC 
// MAGIC   -- The columns must be enumerated rather than using `insert *` since this table uses
// MAGIC   -- generated columns (for partitioning).
// MAGIC   when not matched then insert (
// MAGIC     `pk`
// MAGIC     ,`battery`
// MAGIC     ,`ble_advert_count`
// MAGIC     ,`ble_count`
// MAGIC     ,`ble_time`
// MAGIC     ,`button_pressed`
// MAGIC     ,`course`
// MAGIC     ,`current_uptime`
// MAGIC     ,`device_id`
// MAGIC     ,`elevation`
// MAGIC     ,`fail_safe_current_temperature`
// MAGIC     ,`failsafe_threshold`
// MAGIC     ,`flash_write_count`
// MAGIC     ,`gps_blackout_end_humidity`
// MAGIC     ,`gps_blackout_end_temperature`
// MAGIC     ,`gps_blackout_max_duration`
// MAGIC     ,`gps_blackout_start_humidity`
// MAGIC     ,`gps_blackout_start_temperature`
// MAGIC     ,`gps_blackout_start_time`
// MAGIC     ,`gps_blackout_temperature_threshold`
// MAGIC     ,`gps_fix_request`
// MAGIC     ,`gps_fix_status`
// MAGIC     ,`gps_fix_type`
// MAGIC     ,`gps_heading_accuracy_estimate`
// MAGIC     ,`gps_height_above_mean_sea_level`
// MAGIC     ,`gps_horizontal_accuracy_estimate`
// MAGIC     ,`gps_magnetic_declination`
// MAGIC     ,`gps_magnetic_declination_accuracy`
// MAGIC     ,`gps_metrics_aux_power_time`
// MAGIC     ,`gps_metrics_cno_of_used_sats_in_successful_fixes`
// MAGIC     ,`gps_metrics_cno_of_visible_sats_on_failed_fixes`
// MAGIC     ,`gps_metrics_cno_of_visible_sats_on_successful_fixes`
// MAGIC     ,`gps_metrics_fix_attempts`
// MAGIC     ,`gps_metrics_fix_successes`
// MAGIC     ,`gps_metrics_main_power_time`
// MAGIC     ,`gps_metrics_sats_used_in_successful_fixes`
// MAGIC     ,`gps_metrics_sats_visible_on_failed_fixes`
// MAGIC     ,`gps_metrics_sats_visible_on_successful_fixes`
// MAGIC     ,`gps_metrics_system_uptime`
// MAGIC     ,`gps_metrics_total_horiz_accuracy_estimate`
// MAGIC     ,`gps_metrics_total_seeking_time`
// MAGIC     ,`gps_metrics_total_tracking_time`
// MAGIC     ,`gps_ned_down_velocity`
// MAGIC     ,`gps_ned_east_velocity`
// MAGIC     ,`gps_ned_north_velocity`
// MAGIC     ,`gps_num_satellites_used`
// MAGIC     ,`gps_num_satellites_used_cno_sum`
// MAGIC     ,`gps_num_satellites_visible`
// MAGIC     ,`gps_num_satellites_visible_cno_sum`
// MAGIC     ,`gps_position_dilution_of_precision`
// MAGIC     ,`gps_seeking_time`
// MAGIC     ,`gps_speed_accuracy_estimate`
// MAGIC     ,`gps_time_accuracy_estimate`
// MAGIC     ,`gps_timestamp`
// MAGIC     ,`gps_tracking_time`
// MAGIC     ,`gps_vertical_accuracy_estimate`
// MAGIC     ,`heading`
// MAGIC     ,`humidity`
// MAGIC     ,`ingested_at`
// MAGIC     ,`latitude`
// MAGIC     ,`led_time`
// MAGIC     ,`light_event_timestamp`
// MAGIC     ,`light_event_type`
// MAGIC     ,`light_reading`
// MAGIC     ,`light_readings`
// MAGIC     ,`light_threshold`
// MAGIC     ,`location_accuracy`
// MAGIC     ,`longitude`
// MAGIC     ,`lux`
// MAGIC     ,`previous_time`
// MAGIC     ,`previous_uptime`
// MAGIC     ,`profile_id`
// MAGIC     ,`sequence_base`
// MAGIC     ,`sequence_offset`
// MAGIC     ,`shipment_mode`
// MAGIC     ,`shipment_reset`
// MAGIC     ,`shipment_reset_user`
// MAGIC     ,`shipment_switch`
// MAGIC     ,`shipment_time`
// MAGIC     ,`shock_avg_above_threshold`
// MAGIC     ,`shock_count`
// MAGIC     ,`shock_duration_above_threshold`
// MAGIC     ,`shock_duration_threshold`
// MAGIC     ,`shock_enabled_time`
// MAGIC     ,`shock_mag_threshold`
// MAGIC     ,`shock_peak_magnitude`
// MAGIC     ,`shock_time`
// MAGIC     ,`speed`
// MAGIC     ,`storage_mode`
// MAGIC     ,`switch_to_shipment`
// MAGIC     ,`switch_to_storage`
// MAGIC     ,`tag`
// MAGIC     ,`temperature`
// MAGIC     ,`temperature_humidity_readings`
// MAGIC     ,`time`
// MAGIC     ,`time_in_silent_mode`
// MAGIC     ,`type`
// MAGIC     ,`upload_time`
// MAGIC     ,`uptime`
// MAGIC     ,`voltage`
// MAGIC   ) values (
// MAGIC     src.`pk`
// MAGIC     ,src.`battery`
// MAGIC     ,src.`ble_advert_count`
// MAGIC     ,src.`ble_count`
// MAGIC     ,src.`ble_time`
// MAGIC     ,src.`button_pressed`
// MAGIC     ,src.`course`
// MAGIC     ,src.`current_uptime`
// MAGIC     ,src.`device_id`
// MAGIC     ,src.`elevation`
// MAGIC     ,src.`fail_safe_current_temperature`
// MAGIC     ,src.`failsafe_threshold`
// MAGIC     ,src.`flash_write_count`
// MAGIC     ,src.`gps_blackout_end_humidity`
// MAGIC     ,src.`gps_blackout_end_temperature`
// MAGIC     ,src.`gps_blackout_max_duration`
// MAGIC     ,src.`gps_blackout_start_humidity`
// MAGIC     ,src.`gps_blackout_start_temperature`
// MAGIC     ,src.`gps_blackout_start_time`
// MAGIC     ,src.`gps_blackout_temperature_threshold`
// MAGIC     ,src.`gps_fix_request`
// MAGIC     ,src.`gps_fix_status`
// MAGIC     ,src.`gps_fix_type`
// MAGIC     ,src.`gps_heading_accuracy_estimate`
// MAGIC     ,src.`gps_height_above_mean_sea_level`
// MAGIC     ,src.`gps_horizontal_accuracy_estimate`
// MAGIC     ,src.`gps_magnetic_declination`
// MAGIC     ,src.`gps_magnetic_declination_accuracy`
// MAGIC     ,src.`gps_metrics_aux_power_time`
// MAGIC     ,src.`gps_metrics_cno_of_used_sats_in_successful_fixes`
// MAGIC     ,src.`gps_metrics_cno_of_visible_sats_on_failed_fixes`
// MAGIC     ,src.`gps_metrics_cno_of_visible_sats_on_successful_fixes`
// MAGIC     ,src.`gps_metrics_fix_attempts`
// MAGIC     ,src.`gps_metrics_fix_successes`
// MAGIC     ,src.`gps_metrics_main_power_time`
// MAGIC     ,src.`gps_metrics_sats_used_in_successful_fixes`
// MAGIC     ,src.`gps_metrics_sats_visible_on_failed_fixes`
// MAGIC     ,src.`gps_metrics_sats_visible_on_successful_fixes`
// MAGIC     ,src.`gps_metrics_system_uptime`
// MAGIC     ,src.`gps_metrics_total_horiz_accuracy_estimate`
// MAGIC     ,src.`gps_metrics_total_seeking_time`
// MAGIC     ,src.`gps_metrics_total_tracking_time`
// MAGIC     ,src.`gps_ned_down_velocity`
// MAGIC     ,src.`gps_ned_east_velocity`
// MAGIC     ,src.`gps_ned_north_velocity`
// MAGIC     ,src.`gps_num_satellites_used`
// MAGIC     ,src.`gps_num_satellites_used_cno_sum`
// MAGIC     ,src.`gps_num_satellites_visible`
// MAGIC     ,src.`gps_num_satellites_visible_cno_sum`
// MAGIC     ,src.`gps_position_dilution_of_precision`
// MAGIC     ,src.`gps_seeking_time`
// MAGIC     ,src.`gps_speed_accuracy_estimate`
// MAGIC     ,src.`gps_time_accuracy_estimate`
// MAGIC     ,src.`gps_timestamp`
// MAGIC     ,src.`gps_tracking_time`
// MAGIC     ,src.`gps_vertical_accuracy_estimate`
// MAGIC     ,src.`heading`
// MAGIC     ,src.`humidity`
// MAGIC     ,src.`ingested_at`
// MAGIC     ,src.`latitude`
// MAGIC     ,src.`led_time`
// MAGIC     ,src.`light_event_timestamp`
// MAGIC     ,src.`light_event_type`
// MAGIC     ,src.`light_reading`
// MAGIC     ,src.`light_readings`
// MAGIC     ,src.`light_threshold`
// MAGIC     ,src.`location_accuracy`
// MAGIC     ,src.`longitude`
// MAGIC     ,src.`lux`
// MAGIC     ,src.`previous_time`
// MAGIC     ,src.`previous_uptime`
// MAGIC     ,src.`profile_id`
// MAGIC     ,src.`sequence_base`
// MAGIC     ,src.`sequence_offset`
// MAGIC     ,src.`shipment_mode`
// MAGIC     ,src.`shipment_reset`
// MAGIC     ,src.`shipment_reset_user`
// MAGIC     ,src.`shipment_switch`
// MAGIC     ,src.`shipment_time`
// MAGIC     ,src.`shock_avg_above_threshold`
// MAGIC     ,src.`shock_count`
// MAGIC     ,src.`shock_duration_above_threshold`
// MAGIC     ,src.`shock_duration_threshold`
// MAGIC     ,src.`shock_enabled_time`
// MAGIC     ,src.`shock_mag_threshold`
// MAGIC     ,src.`shock_peak_magnitude`
// MAGIC     ,src.`shock_time`
// MAGIC     ,src.`speed`
// MAGIC     ,src.`storage_mode`
// MAGIC     ,src.`switch_to_shipment`
// MAGIC     ,src.`switch_to_storage`
// MAGIC     ,src.`tag`
// MAGIC     ,src.`temperature`
// MAGIC     ,src.`temperature_humidity_readings`
// MAGIC     ,src.`time`
// MAGIC     ,src.`time_in_silent_mode`
// MAGIC     ,src.`type`
// MAGIC     ,src.`upload_time`
// MAGIC     ,src.`uptime`
// MAGIC     ,src.`voltage`
// MAGIC   )

// COMMAND ----------

val insertedRecordCount = getTargetRecordCount() - prevRecordCount
val duplicateRecordCount = snapshotRecordCount - insertedRecordCount

// COMMAND ----------

spark.sql(s"optimize $catalog.$schema.$stagingTable")

// COMMAND ----------

spark.sql(s"vacuum $catalog.$schema.$stagingTable retain 168 hours")

// COMMAND ----------

// TODO: Write these into a job status table from which we can create a dashboard.
dbutils.notebook.exit(s"""{"status":"Done","insertedRecordCount":$insertedRecordCount,"duplicateRecordCount":$duplicateRecordCount}""")
