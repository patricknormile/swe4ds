view: device_temp_recording_runs_storage {
  sql_table_name: dbt_flierheimer_silver.device_temp_recording_runs_storage ;;
  suggestions: no


  dimension: prim_key {
    type: string
    hidden: yes
    primary_key: yes
    sql: concat(${device_id}, ${started_raw}, ${stopped_raw} ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension_group: started {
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
    sql: ${TABLE}.started_at ;;
  }

  dimension_group: stopped {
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
    sql: ${TABLE}.stopped_at ;;
  }

  dimension_group: recording_time {
    type: duration
    intervals: [minute,hour,day,week,month,quarter,year]
    sql_start: ${TABLE}.started_at ;;
    sql_end: ${TABLE}.stopped_at ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
