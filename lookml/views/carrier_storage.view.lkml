view: carrier_storage {
  sql_table_name: prod_silver.carrier_storage ;;
  suggestions: no

  dimension: address {
    type: string
    sql: ${TABLE}.address ;;
  }

  dimension_group: end_date {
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
    sql: ${TABLE}.end_date_time ;;
  }

  dimension: has_temp_alarm {
    type: number
    sql: ${TABLE}.has_temp_alarm ;;
  }

  dimension: latitude {
    type: number
    sql: ${TABLE}.latitude ;;
  }

  dimension: length_hours {
    type: number
    sql: ${TABLE}.length_hours ;;
  }

  dimension: longitude {
    type: number
    sql: ${TABLE}.longitude ;;
  }

  dimension: max_set_temp {
    type: number
    sql: ${TABLE}.max_set_temp ;;
  }

  dimension: model {
    type: string
    sql: ${TABLE}.model ;;
  }

  dimension: seg_id {
    type: string
    sql: ${TABLE}.seg_id ;;
  }

  dimension: seg_type {
    type: string
    sql: ${TABLE}.seg_type ;;
  }

  dimension_group: start_date {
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
    sql: ${TABLE}.start_date_time ;;
  }

  dimension: temp_alarm_duration {
    type: number
    sql: ${TABLE}.temp_alarm_duration ;;
  }

  dimension: temperature_abuse_percentage {
    type: number
    sql: ${TABLE}.temperature_abuse_percentage ;;
  }

  dimension: trumodel_number {
    type: string
    sql: ${TABLE}.TRUModelNumber ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
