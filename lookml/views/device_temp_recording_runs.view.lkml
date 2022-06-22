view: device_temp_recording_runs {
  derived_table: {
    sql:
    select
      *
    from
     prod_silver.device_temp_recording_runs
    where
      stopped_at > started_at
    ;;
  }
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

  measure: elapsed_time {
    type: sum
    sql: ${stopped_raw} - ${started_raw} ;;
  }

  measure: count {
    type: count
    drill_fields: [id]
  }
}
