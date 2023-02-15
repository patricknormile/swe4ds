view: device_data {
  label: "Device Data"

  derived_table: {
    sql:
      SELECT
        *
      FROM
        `parsyl`.`prod_silver`.device_data
      WHERE
        CASE
          WHEN {% date_start datetime_filter %} IS NOT NULL THEN
            year_month >= date_format({% date_start datetime_filter %}, 'yyyyMM')
            AND recorded_at >= {% date_start datetime_filter %}
          ELSE TRUE
        END
        AND CASE
          WHEN {% date_end datetime_filter %} IS NOT NULL THEN
            year_month <= date_format({% date_end datetime_filter %}, 'yyyyMM')
            AND recorded_at <= {% date_end datetime_filter %}
          ELSE TRUE
        END
    ;;
  }

  filter: datetime_filter {
    label: "Datetime"
    type: date_time
  }

  dimension: battery_mv {
    type: number
    sql: ${TABLE}.battery_mv ;;
  }

  dimension: ble_advert_count {
    type: number
    sql: ${TABLE}.ble_advert_count ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: entered_silent_mode {
    type: yesno
    sql: ${TABLE}.entered_silent_mode ;;
  }

  dimension: epoch_update_current_uptime {
    type: number
    sql: ${TABLE}.epoch_update_current_uptime ;;
  }

  dimension: epoch_update_previous_time {
    type: number
    sql: ${TABLE}.epoch_update_previous_time ;;
  }

  dimension: epoch_update_previous_uptime {
    type: number
    sql: ${TABLE}.epoch_update_previous_uptime ;;
  }

  dimension: evt_button_pressed {
    type: yesno
    sql: ${TABLE}.evt_button_pressed ;;
  }

  dimension: evt_device_mode_to_shipment {
    type: yesno
    sql: ${TABLE}.evt_device_mode_to_shipment ;;
  }

  dimension: evt_device_mode_to_storage {
    type: yesno
    sql: ${TABLE}.evt_device_mode_to_storage ;;
  }

  dimension: evt_mode_switch_to_shipment {
    type: yesno
    sql: ${TABLE}.evt_mode_switch_to_shipment ;;
  }

  dimension: evt_mode_switch_to_storage {
    type: yesno
    sql: ${TABLE}.evt_mode_switch_to_storage ;;
  }

  dimension: gps_course {
    type: number
    sql: ${TABLE}.gps_course ;;
  }

  dimension: gps_elevation {
    type: number
    sql: ${TABLE}.gps_elevation ;;
  }

  dimension: gps_external_temperature {
    type: number
    sql: ${TABLE}.gps_external_temperature ;;
  }

  dimension: gps_fix_request_flags {
    type: number
    sql: ${TABLE}.gps_fix_request_flags ;;
  }

  dimension: gps_fix_type {
    type: string
    sql: ${TABLE}.gps_fix_type ;;
  }

  dimension: gps_heading {
    type: number
    sql: ${TABLE}.gps_heading ;;
  }

  dimension: gps_location_accuracy {
    type: number
    sql: ${TABLE}.gps_location_accuracy ;;
  }

  dimension: gps_speed {
    type: number
    sql: ${TABLE}.gps_speed ;;
  }

  dimension: gps_time_accuracy_estimate {
    type: number
    sql: ${TABLE}.gps_time_accuracy_estimate ;;
  }

  dimension: gps_timestamp {
    type: number
    sql: ${TABLE}.gps_timestamp ;;
  }

  dimension: has_humidity {
    type: yesno
    sql: ${TABLE}.has_humidity ;;
  }

  dimension: has_light {
    type: yesno
    sql: ${TABLE}.has_light ;;
  }

  dimension: has_temperature {
    type: yesno
    sql: ${TABLE}.has_temperature ;;
  }

  dimension: humidity {
    type: number
    sql: ${TABLE}.humidity ;;
  }

  dimension_group: ingested {
    type: time
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.ingested_at ;;
  }

  dimension: latitude {
    type: number
    sql: ${TABLE}.latitude ;;
  }

  dimension: light_evt_reading {
    type: number
    sql: ${TABLE}.light_evt_reading ;;
  }

  dimension: light_evt_threshold_crossed {
    type: string
    sql: ${TABLE}.light_evt_threshold_crossed ;;
  }

  dimension: light_evt_timestamp {
    type: number
    sql: ${TABLE}.light_evt_timestamp ;;
  }

  dimension: longitude {
    type: number
    sql: ${TABLE}.longitude ;;
  }

  dimension: lux {
    type: number
    sql: ${TABLE}.lux ;;
  }

  dimension: pk {
    primary_key: yes
    type: string
    sql: ${TABLE}.pk ;;
  }

  dimension: profile_id {
    type: string
    sql: ${TABLE}.profile_id ;;
  }

  dimension: record_type {
    type: string
    sql: ${TABLE}.record_type ;;
  }

  dimension_group: recorded {
    type: time
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.recorded_at ;;
  }

  dimension_group: event_datetime {
    type: time
    hidden: yes
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.recorded_at ;;
  }

  dimension: earliest_date {
    type: date
    sql:min(${recorded_raw}) ;;
    convert_tz: no
  }

  dimension: latest_date {
    type: date
    sql: max(${recorded_raw};;
    convert_tz: no
  }

  dimension: recorded_at_ms {
    type: number
    sql: ${TABLE}.recorded_at_ms ;;
  }

  dimension: shipment_ended_via_switch {
    type: yesno
    sql: ${TABLE}.shipment_ended_via_switch ;;
  }

  dimension: shipment_reset_succeeded {
    type: yesno
    sql: ${TABLE}.shipment_reset_succeeded ;;
  }

  dimension: shipment_reset_user_id {
    type: string
    sql: ${TABLE}.shipment_reset_user_id ;;
  }

  dimension: shock_avg_above_thresh {
    type: number
    sql: ${TABLE}.shock_avg_above_thresh ;;
  }

  dimension: shock_dur_above_thresh {
    type: number
    sql: ${TABLE}.shock_dur_above_thresh ;;
  }

  dimension: shock_mag_thresh {
    type: number
    sql: ${TABLE}.shock_mag_thresh ;;
  }

  dimension: shock_peak_mag {
    type: number
    sql: ${TABLE}.shock_peak_mag ;;
  }

  dimension: sys_battery_voltage {
    type: number
    sql: ${TABLE}.sys_battery_voltage ;;
  }

  dimension: sys_ble_connection_count {
    type: number
    sql: ${TABLE}.sys_ble_connection_count ;;
  }

  dimension: sys_ble_connection_time {
    type: number
    sql: ${TABLE}.sys_ble_connection_time ;;
  }

  dimension: sys_led_on_time {
    type: number
    sql: ${TABLE}.sys_led_on_time ;;
  }

  dimension: sys_light_readings {
    type: number
    sql: ${TABLE}.sys_light_readings ;;
  }

  dimension: sys_shipment_mode_time {
    type: number
    sql: ${TABLE}.sys_shipment_mode_time ;;
  }

  dimension: sys_shock_count {
    type: number
    sql: ${TABLE}.sys_shock_count ;;
  }

  dimension: sys_shock_enabled_time {
    type: number
    sql: ${TABLE}.sys_shock_enabled_time ;;
  }

  dimension: sys_shock_time {
    type: number
    sql: ${TABLE}.sys_shock_time ;;
  }

  dimension: sys_spi_flash_write_count {
    type: number
    sql: ${TABLE}.sys_spi_flash_write_count ;;
  }

  dimension: sys_temp_hum_readings {
    type: number
    sql: ${TABLE}.sys_temp_hum_readings ;;
  }

  dimension: sys_uptime {
    type: number
    sql: ${TABLE}.sys_uptime ;;
  }

  dimension: tag {
    type: string
    sql: ${TABLE}.tag ;;
  }

  dimension: temperature {
    type: number
    sql: ${TABLE}.temperature ;;
  }

  dimension: time_in_silent_mode {
    type: string
    sql: ${TABLE}.time_in_silent_mode ;;
  }

  dimension: upload_delay {
    type: number
    sql: ${TABLE}.upload_delay ;;
  }

  dimension_group: uploaded_at {
    type: time
    hidden: yes
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.uploaded_at ;;
  }

  dimension: ingest_delay {
    type: number
    sql: ${TABLE}.ingest_delay ;;
  }

  dimension_group: ingested_at {
    type: time
    hidden: yes
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.ingested_at ;;
  }

  dimension: year_month {
    type: string
    sql: ${TABLE}.year_month ;;
  }

  dimension: gps_location {
    label: "GPS Location Reading"
    type: location
    sql_latitude: ${TABLE}.gps_latitude;;
    sql_longitude: ${TABLE}.gps_longitude ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }

  measure: avg_temp {
    type: average_distinct
    sql_distinct_key: ${pk} ;;
    value_format: "0.###"
    sql: ${temperature} ;;
  }

  measure: min_temp {
    type: min
    value_format: "0.###"
    sql: ${temperature} ;;
  }

  measure: max_temp {
    type: max
    value_format: "0.###"
    sql: ${temperature} ;;
  }

  measure: 25_perc_temp {
    type: number
    value_format: "0.###"
    sql: percentile(distinct ${TABLE}.temperature, 0.25) ;;
  }

  measure: 75_perc_temp {
    type: number
    value_format: "0.###"
    sql: percentile(distinct ${TABLE}.temperature, 0.75) ;;
  }

  measure: 95_perc_temp {
    type: number
    value_format: "0.###"
    sql: percentile(distinct ${TABLE}.temperature, 0.95) ;;
  }

  measure: 5_perc_temp {
    type: number
    value_format: "0.###"
    sql: percentile(distinct ${TABLE}.temperature, 0.05) ;;
  }

  measure: 90_perc_temp {
    type: number
    value_format: "0.###"
    sql: percentile(distinct ${TABLE}.temperature, 0.90) ;;
  }

  measure: 10_perc_temp {
    type: number
    value_format: "0.###"
    sql: percentile(distinct ${TABLE}.temperature, 0.10) ;;
  }

  measure: med_temp {
    type: number
    value_format: "0.###"
    sql:percentile(distinct ${TABLE}.temperature, 0.50) ;;
  }


}
