view: device_temp_recording_runs {
  sql_table_name: `parsyl`.`prod_silver`.device_temp_recording_runs ;;
  drill_fields: [id]
  suggestions: no

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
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

  dimension_group: duration {
    type: duration
    sql_start: ${started_raw} ;;
    sql_end: ${stopped_raw} ;;
    intervals: [hour, minute]
  }

  measure: count {
    type: count
    drill_fields: [id]
  }
}
