view: temperature_excursion {
  sql_table_name: `parsyl`.`prod_silver`.temperature_excursion ;;
  suggestions: yes
  label: "Excursions - Temperature"

  dimension: degree_minutes_dim {
    type: number
    sql: ${TABLE}.degree_minutes ;;
  }

  measure: degree_minutes {
    type: number
    sql: ${TABLE}.degree_minutes ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: elapsed_exc_days {
    type: number
    sql: ${TABLE}.elapsed_exc_days ;;
  }

  measure: avg_elapsed_exc_days {
    label: "Elapsed Excursion Days"
    type: average
    sql: ${elapsed_exc_days} ;;
  }

  dimension: elapsed_exc_min {
    type: number
    sql: ${TABLE}.elapsed_exc_min ;;
  }

  measure: avg_elapsed_exc_min {
    label: "Elapsed Excursion Minutes"
    type: average
    sql: ${elapsed_exc_min} ;;
  }

  dimension: exc_id {
    primary_key: yes
    type: string
    sql: ${TABLE}.exc_id ;;
  }

  dimension_group: exc_start_date {
    type: time
    convert_tz: no
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.exc_start_date_time ;;
  }

  dimension_group: excursion_duration {
    type: duration
    sql_start: ${exc_start_date_raw} ;;
    sql_end: ${exc_stop_date_raw} ;;
    intervals: [day, hour, week, minute]
  }

  dimension: exc_start_month {
    hidden: yes
    type: number
    sql: ${TABLE}.exc_start_month ;;
  }

  dimension: exc_start_month_name {
    hidden: yes
    type: string
    sql: ${TABLE}.exc_start_month_name ;;
  }

  dimension: exc_start_year {
    hidden: yes
    type: number
    sql: ${TABLE}.exc_start_year ;;
  }

  dimension_group: exc_stop_date {
    type: time
    convert_tz: no
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.exc_stop_date_time ;;
  }

  dimension: polarity {
    type: string
    sql: case when ${TABLE}.polarity = 't' THEN 'above' ELSE 'below' END;;
  }

  dimension: severity {
    type: number
    sql: ${TABLE}.severity ;;
  }

  measure: count {
    type: count
    drill_fields: [device_id]
  }
}
