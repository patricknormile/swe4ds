view: temp_exc_info_shipments {
  sql_table_name: `parsyl`.`prod_silver`.temp_exc_info_shipments ;;
  suggestions: yes

  dimension: prim_key {
    type: string
    hidden: yes
    primary_key: yes
    sql: concat(${exc_id}, ${device_id}, ${exc_start_date_date}, ${exc_start_date_time}) ;;
  }


  dimension: arrival_month {
    type: number
    hidden: yes
    sql: ${TABLE}.arrival_month ;;
  }

  dimension: arrival_month_name {
    type: string
    hidden: yes
    sql: ${TABLE}.arrival_month_name ;;
  }

  dimension: arrival_year {
    type: number
    hidden: yes
    sql: ${TABLE}.arrival_year ;;
  }

  dimension: company_id {
    type: string
    hidden: yes
    sql: ${TABLE}.company_id ;;
  }

  dimension: company_name {
    type: string
    sql: ${TABLE}.company_name ;;
  }

  dimension: degree_minutes_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.degree_minutes ;;
  }

  measure: degree_minutes {
    type: number
    hidden: yes
    sql: ${TABLE}.degree_minutes ;;
  }

  dimension: departure_month {
    type: number
    hidden: yes
    sql: ${TABLE}.departure_month ;;
  }

  dimension: departure_month_name {
    type: string
    hidden: yes
    sql: ${TABLE}.departure_month_name ;;
  }

  dimension: departure_year {
    type: number
    hidden: yes
    sql: ${TABLE}.departure_year ;;
  }

  dimension: destination {
    type: string
    sql: ${TABLE}.destination ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: elapsed_exc_days {
    type: number
    hidden: yes
    sql: ${TABLE}.elapsed_exc_days ;;
  }

  dimension: elapsed_exc_min {
    type: number
    hidden: yes
    sql: ${TABLE}.elapsed_exc_min ;;
  }

  dimension: exc_id {
    type: string
    sql: ${TABLE}.exc_id;;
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

  dimension: exc_type {
    type: string
    sql: ${TABLE}.exc_type ;;
  }

  dimension: goods {
    type: string
    sql: ${TABLE}.goods ;;
  }

  dimension: origin {
    type: string
    sql: ${TABLE}.origin ;;
  }

  dimension: polarity {
    type: string
    sql: ${TABLE}.polarity ;;
  }

  dimension: severity {
    type: number
    sql: ${TABLE}.severity ;;
  }

  dimension_group: ship_end_date {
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
    sql: ${TABLE}.ship_end_date_time ;;
  }

  dimension_group: ship_start_date {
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
    sql: ${TABLE}.ship_start_date_time ;;
  }

  dimension: shipment_id {
    type: string
    sql: ${TABLE}.shipment_id ;;
  }

  measure: count {
    type: count
    drill_fields: [company_name, departure_month_name, arrival_month_name]
  }
}
