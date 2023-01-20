view: carrier_storage {
  sql_table_name: `parsyl`.`prod_silver`.carrier_storage ;;
  suggestions: no

  dimension: country {
    type: string
    sql: ${TABLE}.country ;;
  }
  dimension: country_code {
    type: string
    sql: ${TABLE}.country_code ;;
  }
  dimension: state_full {
    type: string
    sql: ${TABLE}.state_full ;;
  }
  dimension: state_iso3166 {
    type: string
    sql: ${TABLE}.state_iso3166 ;;
  }
  dimension: county {
    type: string
    sql: ${TABLE}.county ;;
  }
  dimension: city {
    type: string
    sql: ${TABLE}.city ;;
  }
  dimension: post_code {
    type: string
    sql: ${TABLE}.post_code ;;
  }
  dimension: zip_code {
    type: zipcode
    sql: ${TABLE}.post_code ;;
  }
  dimension: street {
    type: string
    sql: ${TABLE}.street ;;
  }
  dimension: house_number {
    type: string
    sql: ${TABLE}.house_number ;;
  }
  dimension: town {
    type: string
    sql: ${TABLE}.town ;;
  }
  dimension: neighbourhood {
    type: string
    sql: ${TABLE}.neighbourhood ;;
  }
  dimension_group: date {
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
    sql: ${TABLE}.date_time ;;
  }
  measure: has_temp_alarm {
    type: average
    sql: ${TABLE}.has_temp_alarm ;;
  }
  dimension: latitude {
    type: number
    sql: ${TABLE}.latitude ;;
  }
  measure: avg_length_hours {
    type: average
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
  dimension: location {
    type: location
    sql_latitude: ${latitude} ;;
    sql_longitude: ${longitude} ;;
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
  measure: avg_temp_alarm_duration {
    type: average
    sql: ${TABLE}.temp_alarm_duration ;;
  }
  measure: avg_temperature_abuse_percentage {
    type: average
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
