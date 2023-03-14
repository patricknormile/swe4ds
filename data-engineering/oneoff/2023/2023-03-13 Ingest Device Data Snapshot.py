# Databricks notebook source
location = 's3://device-data-snapshot-2023-03-11.data.parsyl.com/*.json'

df = spark.read.json(location)

# COMMAND ----------

from pyspark.sql.functions import to_timestamp, from_unixtime, col, sha2, concat_ws

df = df \
    .withColumn("ingested_at", to_timestamp(from_unixtime(col("time") / 1000))) \
    .withColumn("pk", sha2(concat_ws("-", col("device_id"), col("type"), col("time")), 256))

# COMMAND ----------

df.createOrReplaceTempView('device_data_snapshot_2023_03_11')

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace table parsyl_dev.data_engineering.device_data_snapshot (
# MAGIC   `pk` string,
# MAGIC   `device_id` string,
# MAGIC   `type` tinyint,
# MAGIC   `time` bigint,
# MAGIC   `profile_id` bigint,
# MAGIC   `upload_time` bigint,
# MAGIC   `ingested_at` timestamp,
# MAGIC   `year` int generated always as (year(ingested_at)),
# MAGIC   `month` int generated always as (month(ingested_at)),
# MAGIC   `temperature` double,
# MAGIC   `humidity` double,
# MAGIC   `shock_avg_above_threshold` double,
# MAGIC   `shock_duration_above_threshold` int,
# MAGIC   `shock_peak_magnitude` double,
# MAGIC   `shock_mag_threshold` double,
# MAGIC   `shock_duration_threshold` int,
# MAGIC   `lux` double,
# MAGIC   `battery` smallint,
# MAGIC   `switch_to_storage` boolean,
# MAGIC   `switch_to_shipment` boolean,
# MAGIC   `button_pressed` boolean,
# MAGIC   `storage_mode` boolean,
# MAGIC   `shipment_mode` boolean,
# MAGIC   `previous_time` bigint,
# MAGIC   `current_uptime` bigint,
# MAGIC   `previous_uptime` bigint,
# MAGIC   `light_event_type` tinyint,
# MAGIC   `light_event_timestamp` bigint,
# MAGIC   `light_reading` double,
# MAGIC   `light_threshold` double,
# MAGIC   `uptime` bigint,
# MAGIC   `shipment_time` bigint,
# MAGIC   `voltage` smallint,
# MAGIC   `ble_count` bigint,
# MAGIC   `ble_time` bigint,
# MAGIC   `ble_advert_count` bigint,
# MAGIC   `temperature_humidity_readings` bigint,
# MAGIC   `light_readings` bigint,
# MAGIC   `shock_count` bigint,
# MAGIC   `shock_time` bigint,
# MAGIC   `shock_enabled_time` bigint,
# MAGIC   `led_time` bigint,
# MAGIC   `flash_write_count` bigint,
# MAGIC   `latitude` double,
# MAGIC   `longitude` double,
# MAGIC   `elevation` double,
# MAGIC   `course` double,
# MAGIC   `heading` double,
# MAGIC   `speed` double,
# MAGIC   `location_accuracy` double,
# MAGIC   `shipment_reset` smallint,
# MAGIC   `shipment_reset_user` string,
# MAGIC   `shipment_switch` boolean,
# MAGIC   `tag` string,
# MAGIC   `sequence_base` bigint,
# MAGIC   `sequence_offset` bigint,
# MAGIC   `time_in_silent_mode` bigint,
# MAGIC   `gps_timestamp` bigint,
# MAGIC   `gps_time_accuracy_estimate` bigint,
# MAGIC   `gps_fix_request` smallint,
# MAGIC   `gps_fix_type` tinyint,
# MAGIC   `gps_fix_status` tinyint,
# MAGIC   `gps_num_satellites_used` smallint,
# MAGIC   `gps_num_satellites_used_cno_sum` int,
# MAGIC   `gps_num_satellites_visible` smallint,
# MAGIC   `gps_num_satellites_visible_cno_sum` int,
# MAGIC   `gps_seeking_time` int,
# MAGIC   `gps_tracking_time` int,
# MAGIC   `gps_height_above_mean_sea_level` double,
# MAGIC   `gps_horizontal_accuracy_estimate` double,
# MAGIC   `gps_vertical_accuracy_estimate` double,
# MAGIC   `gps_ned_north_velocity` double,
# MAGIC   `gps_ned_east_velocity` double,
# MAGIC   `gps_ned_down_velocity` double,
# MAGIC   `gps_speed_accuracy_estimate` double,
# MAGIC   `gps_heading_accuracy_estimate` double,
# MAGIC   `gps_position_dilution_of_precision` double,
# MAGIC   `gps_magnetic_declination` double,
# MAGIC   `gps_magnetic_declination_accuracy` double,
# MAGIC   `gps_metrics_system_uptime` bigint,
# MAGIC   `gps_metrics_main_power_time` bigint,
# MAGIC   `gps_metrics_aux_power_time` bigint,
# MAGIC   `gps_metrics_total_seeking_time` bigint,
# MAGIC   `gps_metrics_total_tracking_time` bigint,
# MAGIC   `gps_metrics_fix_attempts` smallint,
# MAGIC   `gps_metrics_fix_successes` smallint,
# MAGIC   `gps_metrics_sats_visible_on_failed_fixes` smallint,
# MAGIC   `gps_metrics_cno_of_visible_sats_on_failed_fixes` int,
# MAGIC   `gps_metrics_sats_visible_on_successful_fixes` int,
# MAGIC   `gps_metrics_cno_of_visible_sats_on_successful_fixes` int,
# MAGIC   `gps_metrics_sats_used_in_successful_fixes` smallint,
# MAGIC   `gps_metrics_cno_of_used_sats_in_successful_fixes` int,
# MAGIC   `gps_metrics_total_horiz_accuracy_estimate` bigint,
# MAGIC   `fail_safe_current_temperature` double,
# MAGIC   `failsafe_threshold` double,
# MAGIC   `gps_blackout_start_time` bigint,
# MAGIC   `gps_blackout_start_temperature` double,
# MAGIC   `gps_blackout_start_humidity` double,
# MAGIC   `gps_blackout_end_temperature` double,
# MAGIC   `gps_blackout_end_humidity` double,
# MAGIC   `gps_blackout_max_duration` int,
# MAGIC   `gps_blackout_temperature_threshold` double
# MAGIC )
# MAGIC partitioned by (year, month)

# COMMAND ----------

# MAGIC %sql
# MAGIC insert into parsyl_dev.data_engineering.device_data_snapshot (
# MAGIC   `pk`
# MAGIC   ,`battery`
# MAGIC   ,`ble_advert_count`
# MAGIC   ,`ble_count`
# MAGIC   ,`ble_time`
# MAGIC   ,`button_pressed`
# MAGIC   ,`course`
# MAGIC   ,`current_uptime`
# MAGIC   ,`device_id`
# MAGIC   ,`elevation`
# MAGIC   ,`fail_safe_current_temperature`
# MAGIC   ,`failsafe_threshold`
# MAGIC   ,`flash_write_count`
# MAGIC   ,`gps_blackout_end_humidity`
# MAGIC   ,`gps_blackout_end_temperature`
# MAGIC   ,`gps_blackout_max_duration`
# MAGIC   ,`gps_blackout_start_humidity`
# MAGIC   ,`gps_blackout_start_temperature`
# MAGIC   ,`gps_blackout_start_time`
# MAGIC   ,`gps_blackout_temperature_threshold`
# MAGIC   ,`gps_fix_request`
# MAGIC   ,`gps_fix_status`
# MAGIC   ,`gps_fix_type`
# MAGIC   ,`gps_heading_accuracy_estimate`
# MAGIC   ,`gps_height_above_mean_sea_level`
# MAGIC   ,`gps_horizontal_accuracy_estimate`
# MAGIC   ,`gps_magnetic_declination`
# MAGIC   ,`gps_magnetic_declination_accuracy`
# MAGIC   ,`gps_metrics_aux_power_time`
# MAGIC   ,`gps_metrics_cno_of_used_sats_in_successful_fixes`
# MAGIC   ,`gps_metrics_cno_of_visible_sats_on_failed_fixes`
# MAGIC   ,`gps_metrics_cno_of_visible_sats_on_successful_fixes`
# MAGIC   ,`gps_metrics_fix_attempts`
# MAGIC   ,`gps_metrics_fix_successes`
# MAGIC   ,`gps_metrics_main_power_time`
# MAGIC   ,`gps_metrics_sats_used_in_successful_fixes`
# MAGIC   ,`gps_metrics_sats_visible_on_failed_fixes`
# MAGIC   ,`gps_metrics_sats_visible_on_successful_fixes`
# MAGIC   ,`gps_metrics_system_uptime`
# MAGIC   ,`gps_metrics_total_horiz_accuracy_estimate`
# MAGIC   ,`gps_metrics_total_seeking_time`
# MAGIC   ,`gps_metrics_total_tracking_time`
# MAGIC   ,`gps_ned_down_velocity`
# MAGIC   ,`gps_ned_east_velocity`
# MAGIC   ,`gps_ned_north_velocity`
# MAGIC   ,`gps_num_satellites_used`
# MAGIC   ,`gps_num_satellites_used_cno_sum`
# MAGIC   ,`gps_num_satellites_visible`
# MAGIC   ,`gps_num_satellites_visible_cno_sum`
# MAGIC   ,`gps_position_dilution_of_precision`
# MAGIC   ,`gps_seeking_time`
# MAGIC   ,`gps_speed_accuracy_estimate`
# MAGIC   ,`gps_time_accuracy_estimate`
# MAGIC   ,`gps_timestamp`
# MAGIC   ,`gps_tracking_time`
# MAGIC   ,`gps_vertical_accuracy_estimate`
# MAGIC   ,`heading`
# MAGIC   ,`humidity`
# MAGIC   ,`ingested_at`
# MAGIC   ,`latitude`
# MAGIC   ,`led_time`
# MAGIC   ,`light_event_timestamp`
# MAGIC   ,`light_event_type`
# MAGIC   ,`light_reading`
# MAGIC   ,`light_readings`
# MAGIC   ,`light_threshold`
# MAGIC   ,`location_accuracy`
# MAGIC   ,`longitude`
# MAGIC   ,`lux`
# MAGIC   ,`previous_time`
# MAGIC   ,`previous_uptime`
# MAGIC   ,`profile_id`
# MAGIC   ,`sequence_base`
# MAGIC   ,`sequence_offset`
# MAGIC   ,`shipment_mode`
# MAGIC   ,`shipment_reset`
# MAGIC   ,`shipment_reset_user`
# MAGIC   ,`shipment_switch`
# MAGIC   ,`shipment_time`
# MAGIC   ,`shock_avg_above_threshold`
# MAGIC   ,`shock_count`
# MAGIC   ,`shock_duration_above_threshold`
# MAGIC   ,`shock_duration_threshold`
# MAGIC   ,`shock_enabled_time`
# MAGIC   ,`shock_mag_threshold`
# MAGIC   ,`shock_peak_magnitude`
# MAGIC   ,`shock_time`
# MAGIC   ,`speed`
# MAGIC   ,`storage_mode`
# MAGIC   ,`switch_to_shipment`
# MAGIC   ,`switch_to_storage`
# MAGIC   ,`tag`
# MAGIC   ,`temperature`
# MAGIC   ,`temperature_humidity_readings`
# MAGIC   ,`time`
# MAGIC   ,`time_in_silent_mode`
# MAGIC   ,`type`
# MAGIC   ,`upload_time`
# MAGIC   ,`uptime`
# MAGIC   ,`voltage`
# MAGIC )
# MAGIC select
# MAGIC    `pk`
# MAGIC   ,`battery`::smallint
# MAGIC   ,`ble_advert_count`
# MAGIC   ,`ble_count`
# MAGIC   ,`ble_time`
# MAGIC   ,`button_pressed`
# MAGIC   ,`course`
# MAGIC   ,`current_uptime`
# MAGIC   ,`device_id`
# MAGIC   ,`elevation`
# MAGIC   ,`fail_safe_current_temperature`
# MAGIC   ,`failsafe_threshold`
# MAGIC   ,`flash_write_count`
# MAGIC   ,`gps_blackout_end_humidity`
# MAGIC   ,`gps_blackout_end_temperature`
# MAGIC   ,`gps_blackout_max_duration`::int
# MAGIC   ,`gps_blackout_start_humidity`
# MAGIC   ,`gps_blackout_start_temperature`
# MAGIC   ,`gps_blackout_start_time`
# MAGIC   ,`gps_blackout_temperature_threshold`
# MAGIC   ,`gps_fix_request`::smallint
# MAGIC   ,`gps_fix_status`::tinyint
# MAGIC   ,`gps_fix_type`::tinyint
# MAGIC   ,`gps_heading_accuracy_estimate`
# MAGIC   ,`gps_height_above_mean_sea_level`
# MAGIC   ,`gps_horizontal_accuracy_estimate`
# MAGIC   ,`gps_magnetic_declination`
# MAGIC   ,`gps_magnetic_declination_accuracy`
# MAGIC   ,`gps_metrics_aux_power_time`
# MAGIC   ,`gps_metrics_cno_of_used_sats_in_successful_fixes`::int
# MAGIC   ,`gps_metrics_cno_of_visible_sats_on_failed_fixes`::int
# MAGIC   ,`gps_metrics_cno_of_visible_sats_on_successful_fixes`::int
# MAGIC   ,`gps_metrics_fix_attempts`::smallint
# MAGIC   ,`gps_metrics_fix_successes`::smallint
# MAGIC   ,`gps_metrics_main_power_time`
# MAGIC   ,`gps_metrics_sats_used_in_successful_fixes`::smallint
# MAGIC   ,`gps_metrics_sats_visible_on_failed_fixes`::smallint
# MAGIC   ,`gps_metrics_sats_visible_on_successful_fixes`::int
# MAGIC   ,`gps_metrics_system_uptime`
# MAGIC   ,`gps_metrics_total_horiz_accuracy_estimate`
# MAGIC   ,`gps_metrics_total_seeking_time`
# MAGIC   ,`gps_metrics_total_tracking_time`
# MAGIC   ,`gps_ned_down_velocity`
# MAGIC   ,`gps_ned_east_velocity`
# MAGIC   ,`gps_ned_north_velocity`
# MAGIC   ,`gps_num_satellites_used`::smallint
# MAGIC   ,`gps_num_satellites_used_cno_sum`::int
# MAGIC   ,`gps_num_satellites_visible`::smallint
# MAGIC   ,`gps_num_satellites_visible_cno_sum`::int
# MAGIC   ,`gps_position_dilution_of_precision`
# MAGIC   ,`gps_seeking_time`::int
# MAGIC   ,`gps_speed_accuracy_estimate`
# MAGIC   ,`gps_time_accuracy_estimate`
# MAGIC   ,`gps_timestamp`
# MAGIC   ,`gps_tracking_time`::int
# MAGIC   ,`gps_vertical_accuracy_estimate`
# MAGIC   ,`heading`
# MAGIC   ,`humidity`
# MAGIC   ,`ingested_at`
# MAGIC   ,`latitude`
# MAGIC   ,`led_time`
# MAGIC   ,`light_event_timestamp`
# MAGIC   ,`light_event_type`::tinyint
# MAGIC   ,`light_reading`
# MAGIC   ,`light_readings`
# MAGIC   ,`light_threshold`
# MAGIC   ,`location_accuracy`
# MAGIC   ,`longitude`
# MAGIC   ,`lux`
# MAGIC   ,`previous_time`
# MAGIC   ,`previous_uptime`
# MAGIC   ,`profile_id`
# MAGIC   ,`sequence_base`
# MAGIC   ,`sequence_offset`
# MAGIC   ,`shipment_mode`
# MAGIC   ,`shipment_reset`::smallint
# MAGIC   ,`shipment_reset_user`
# MAGIC   ,`shipment_switch`
# MAGIC   ,`shipment_time`
# MAGIC   ,`shock_avg_above_threshold`
# MAGIC   ,`shock_count`
# MAGIC   ,`shock_duration_above_threshold`::int
# MAGIC   ,`shock_duration_threshold`::int
# MAGIC   ,`shock_enabled_time`
# MAGIC   ,`shock_mag_threshold`
# MAGIC   ,`shock_peak_magnitude`
# MAGIC   ,`shock_time`
# MAGIC   ,`speed`
# MAGIC   ,`storage_mode`
# MAGIC   ,`switch_to_shipment`
# MAGIC   ,`switch_to_storage`
# MAGIC   ,`tag`
# MAGIC   ,`temperature`
# MAGIC   ,`temperature_humidity_readings`
# MAGIC   ,`time`
# MAGIC   ,`time_in_silent_mode`
# MAGIC   ,`type`::tinyint
# MAGIC   ,`upload_time`
# MAGIC   ,`uptime`
# MAGIC   ,`voltage`::smallint
# MAGIC from device_data_snapshot_2023_03_11

# COMMAND ----------

# MAGIC %sql select * from parsyl_dev.data_engineering.device_data_snapshot limit 100

# COMMAND ----------

# MAGIC %md
# MAGIC The following cell contains a record of the SQL that was run using Databricks SQL. It was not executed in this notebook directly.

# COMMAND ----------

# MAGIC %sql
# MAGIC drop table parsyl.prod_bronze.device_data;
# MAGIC drop table parsyl.prod_bronze.device_data_staging;
# MAGIC 
# MAGIC alter schema parsyl.device_data owner to `Data Engineering`;
# MAGIC 
# MAGIC create table parsyl.device_data.device_data (
# MAGIC   `pk` string,
# MAGIC   `device_id` string,
# MAGIC   `type` tinyint,
# MAGIC   `time` bigint,
# MAGIC   `profile_id` bigint,
# MAGIC   `upload_time` bigint,
# MAGIC   `ingested_at` timestamp,
# MAGIC   `year` int generated always as (year(ingested_at)),
# MAGIC   `month` int generated always as (month(ingested_at)),
# MAGIC   `temperature` double,
# MAGIC   `humidity` double,
# MAGIC   `shock_avg_above_threshold` double,
# MAGIC   `shock_duration_above_threshold` int,
# MAGIC   `shock_peak_magnitude` double,
# MAGIC   `shock_mag_threshold` double,
# MAGIC   `shock_duration_threshold` int,
# MAGIC   `lux` double,
# MAGIC   `battery` smallint,
# MAGIC   `switch_to_storage` boolean,
# MAGIC   `switch_to_shipment` boolean,
# MAGIC   `button_pressed` boolean,
# MAGIC   `storage_mode` boolean,
# MAGIC   `shipment_mode` boolean,
# MAGIC   `previous_time` bigint,
# MAGIC   `current_uptime` bigint,
# MAGIC   `previous_uptime` bigint,
# MAGIC   `light_event_type` tinyint,
# MAGIC   `light_event_timestamp` bigint,
# MAGIC   `light_reading` double,
# MAGIC   `light_threshold` double,
# MAGIC   `uptime` bigint,
# MAGIC   `shipment_time` bigint,
# MAGIC   `voltage` smallint,
# MAGIC   `ble_count` bigint,
# MAGIC   `ble_time` bigint,
# MAGIC   `ble_advert_count` bigint,
# MAGIC   `temperature_humidity_readings` bigint,
# MAGIC   `light_readings` bigint,
# MAGIC   `shock_count` bigint,
# MAGIC   `shock_time` bigint,
# MAGIC   `shock_enabled_time` bigint,
# MAGIC   `led_time` bigint,
# MAGIC   `flash_write_count` bigint,
# MAGIC   `latitude` double,
# MAGIC   `longitude` double,
# MAGIC   `elevation` double,
# MAGIC   `course` double,
# MAGIC   `heading` double,
# MAGIC   `speed` double,
# MAGIC   `location_accuracy` double,
# MAGIC   `shipment_reset` smallint,
# MAGIC   `shipment_reset_user` string,
# MAGIC   `shipment_switch` boolean,
# MAGIC   `tag` string,
# MAGIC   `sequence_base` bigint,
# MAGIC   `sequence_offset` bigint,
# MAGIC   `time_in_silent_mode` bigint,
# MAGIC   `gps_timestamp` bigint,
# MAGIC   `gps_time_accuracy_estimate` bigint,
# MAGIC   `gps_fix_request` smallint,
# MAGIC   `gps_fix_type` tinyint,
# MAGIC   `gps_fix_status` tinyint,
# MAGIC   `gps_num_satellites_used` smallint,
# MAGIC   `gps_num_satellites_used_cno_sum` int,
# MAGIC   `gps_num_satellites_visible` smallint,
# MAGIC   `gps_num_satellites_visible_cno_sum` int,
# MAGIC   `gps_seeking_time` int,
# MAGIC   `gps_tracking_time` int,
# MAGIC   `gps_height_above_mean_sea_level` double,
# MAGIC   `gps_horizontal_accuracy_estimate` double,
# MAGIC   `gps_vertical_accuracy_estimate` double,
# MAGIC   `gps_ned_north_velocity` double,
# MAGIC   `gps_ned_east_velocity` double,
# MAGIC   `gps_ned_down_velocity` double,
# MAGIC   `gps_speed_accuracy_estimate` double,
# MAGIC   `gps_heading_accuracy_estimate` double,
# MAGIC   `gps_position_dilution_of_precision` double,
# MAGIC   `gps_magnetic_declination` double,
# MAGIC   `gps_magnetic_declination_accuracy` double,
# MAGIC   `gps_metrics_system_uptime` bigint,
# MAGIC   `gps_metrics_main_power_time` bigint,
# MAGIC   `gps_metrics_aux_power_time` bigint,
# MAGIC   `gps_metrics_total_seeking_time` bigint,
# MAGIC   `gps_metrics_total_tracking_time` bigint,
# MAGIC   `gps_metrics_fix_attempts` smallint,
# MAGIC   `gps_metrics_fix_successes` smallint,
# MAGIC   `gps_metrics_sats_visible_on_failed_fixes` smallint,
# MAGIC   `gps_metrics_cno_of_visible_sats_on_failed_fixes` int,
# MAGIC   `gps_metrics_sats_visible_on_successful_fixes` int,
# MAGIC   `gps_metrics_cno_of_visible_sats_on_successful_fixes` int,
# MAGIC   `gps_metrics_sats_used_in_successful_fixes` smallint,
# MAGIC   `gps_metrics_cno_of_used_sats_in_successful_fixes` int,
# MAGIC   `gps_metrics_total_horiz_accuracy_estimate` bigint,
# MAGIC   `fail_safe_current_temperature` double,
# MAGIC   `failsafe_threshold` double,
# MAGIC   `gps_blackout_start_time` bigint,
# MAGIC   `gps_blackout_start_temperature` double,
# MAGIC   `gps_blackout_start_humidity` double,
# MAGIC   `gps_blackout_end_temperature` double,
# MAGIC   `gps_blackout_end_humidity` double,
# MAGIC   `gps_blackout_max_duration` int,
# MAGIC   `gps_blackout_temperature_threshold` double
# MAGIC )
# MAGIC partitioned by (year, month);
# MAGIC 
# MAGIC insert into parsyl.device_data.device_data
# MAGIC select * from parsyl_dev.data_engineering.device_data_snapshot;
# MAGIC 
# MAGIC optimize parsyl_dev.data_engineering.device_data_snapshot zorder by (ingested_at);
