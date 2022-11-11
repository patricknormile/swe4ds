view: temp_excursion_insurance {
  sql_table_name: prod_silver.temp_excursion_insurance ;;
  suggestions: yes

  dimension: degree_minutes {
    type: number
    sql: ${TABLE}.degree_minutes ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }


  dimension: exc_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.exc_id ;;
  }

  dimension: shipment_id {
    type: string
    sql: ${TABLE}.shipment_id ;;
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

  dimension_group: excursion_duration {
    type: duration
    sql_start: ${exc_start_date_raw} ;;
    sql_end: ${exc_stop_date_raw} ;;
    intervals: [day, hour, week, minute]
  }


  dimension: polarity {
    type: yesno
    hidden: yes
    sql: ${TABLE}.polarity ;;
  }


  dimension: severity {
    type: number
    sql: ${TABLE}.severity ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
