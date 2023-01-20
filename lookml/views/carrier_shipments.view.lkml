view: carrier_shipments {
  sql_table_name: `parsyl`.`prod_silver`.carrier_shipments ;;
  suggestions: no
  dimension: conveyance {
    type: string
    sql: ${TABLE}.conveyance ;;
  }

  dimension: end_country {
    type: string
    sql: ${TABLE}.end_country ;;
  }
  dimension: end_country_code {
    type: string
    sql: ${TABLE}.end_country_code ;;
  }
  dimension: end_state_full {
    type: string
    sql: ${TABLE}.end_state_full ;;
  }
  dimension: end_state_iso3166 {
    type: string
    sql: ${TABLE}.end_state_iso3166 ;;
  }
  dimension: end_county {
    type: string
    sql: ${TABLE}.end_county ;;
  }
  dimension: end_city {
    type: string
    sql: ${TABLE}.end_city ;;
  }
  dimension: end_post_code {
    type: string
    sql: ${TABLE}.end_post_code ;;
  }
  dimension: end_zip_code {
    type: zipcode
    sql: ${TABLE}.end_post_code ;;
  }
  dimension: end_street {
    type: string
    sql: ${TABLE}.end_street ;;
  }
  dimension: end_house_number {
    type: string
    sql: ${TABLE}.end_house_number ;;
  }
  dimension: end_town {
    type: string
    sql: ${TABLE}.end_town ;;
  }
  dimension: end_neighbourhood {
    type: string
    sql: ${TABLE}.end_neighbourhood ;;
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
  measure: has_temp_alarm {
    type: average
    sql: ${TABLE}.has_temp_alarm ;;
  }
  measure: avg_length_hours {
    type: average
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
  dimension: start_country {
    type: string
    sql: ${TABLE}.start_country ;;
  }
  dimension: start_country_code {
    type: string
    sql: ${TABLE}.start_country_code ;;
  }
  dimension: start_state_full {
    type: string
    sql: ${TABLE}.start_state_full ;;
  }
  dimension: start_state_iso3166 {
    type: string
    sql: ${TABLE}.start_state_iso3166 ;;
  }
  dimension: start_county {
    type: string
    sql: ${TABLE}.start_county ;;
  }
  dimension: start_city {
    type: string
    sql: ${TABLE}.start_city ;;
  }
  dimension: start_post_code {
    type: string
    sql: ${TABLE}.start_post_code ;;
  }
  dimension: start_zip_code {
    type: zipcode
    sql: ${TABLE}.start_post_code ;;
  }
  dimension: start_street {
    type: string
    sql: ${TABLE}.start_street ;;
  }
  dimension: start_house_number {
    type: string
    sql: ${TABLE}.start_house_number ;;
  }
  dimension: start_town {
    type: string
    sql: ${TABLE}.start_town ;;
  }
  dimension: start_neighbourhood {
    type: string
    sql: ${TABLE}.start_neighbourhood ;;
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
