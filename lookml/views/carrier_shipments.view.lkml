view: carrier_shipments {
  sql_table_name: prod_silver.carrier_shipments ;;
  suggestions: no

  dimension: conveyance {
    type: string
    sql: ${TABLE}.conveyance ;;
  }

  dimension: end_address {
    type: string
    sql: ${TABLE}.end_address ;;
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

  dimension: end_latitude {
    type: number
    sql: ${TABLE}.end_latitude ;;
  }

  dimension: end_longitude {
    type: number
    sql: ${TABLE}.end_longitude ;;
  }

  dimension: end_location {
    type: location
    sql_latitude: ${end_latitude} ;;
    sql_longitude: ${end_longitude} ;;
  }

  dimension: has_temp_alarm {
    type: number
    sql: ${TABLE}.has_temp_alarm ;;
  }

  dimension: length_hours {
    type: number
    sql: ${TABLE}.length_hours ;;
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

  dimension: start_address {
    type: string
    sql: ${TABLE}.start_address ;;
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

  dimension: start_latitude {
    type: number
    sql: ${TABLE}.start_latitude ;;
  }

  dimension: start_longitude {
    type: number
    sql: ${TABLE}.start_longitude ;;
  }

  dimension: start_location {
    type: location
    sql_latitude: ${start_latitude} ;;
    sql_longitude: ${start_longitude} ;;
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
