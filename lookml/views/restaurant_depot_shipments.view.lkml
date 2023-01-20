view: restaurant_depot_shipments {
  sql_table_name: `parsyl`.`prod_silver`.restaurant_depot_shipments ;;
  drill_fields: [id]
  suggestions: no

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: arrival_month {
    type: number
    sql: ${TABLE}.arrival_month ;;
  }

  dimension: arrival_year {
    type: number
    sql: ${TABLE}.arrival_year ;;
  }

  dimension_group: arrived {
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
    sql: ${TABLE}.arrived_at ;;
  }

  dimension: auto_generated {
    type: yesno
    sql: ${TABLE}.auto_generated ;;
  }

  dimension: cdt_end_tod {
    type: string
    sql: ${TABLE}.cdt_end_tod ;;
  }

  dimension: cdt_start_hour {
    type: number
    sql: ${TABLE}.cdt_start_hour ;;
  }

  dimension: cdt_start_tod {
    type: string
    sql: ${TABLE}.cdt_start_tod ;;
  }

  dimension: cdt_stop_hour {
    type: number
    sql: ${TABLE}.cdt_stop_hour ;;
  }

  dimension: company_id {
    type: string
    sql: ${TABLE}.company_id ;;
  }

  dimension: company_name {
    type: string
    sql: ${TABLE}.company_name ;;
  }

  dimension: conveyance_1 {
    type: string
    sql: ${TABLE}.conveyance_1 ;;
  }

  dimension: conveyance_2 {
    type: string
    sql: ${TABLE}.conveyance_2 ;;
  }

  dimension_group: created {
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
    sql: ${TABLE}.created_at ;;
  }

  dimension_group: departed {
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
    sql: ${TABLE}.departed_at ;;
  }

  dimension: departure_month {
    type: number
    sql: ${TABLE}.departure_month ;;
  }

  dimension: departure_year {
    type: number
    sql: ${TABLE}.departure_year ;;
  }

  dimension: description {
    type: string
    sql: ${TABLE}.description ;;
  }

  dimension: destination {
    type: string
    sql: ${TABLE}.destination ;;
  }

  dimension: destination_country {
    type: string
    sql: ${TABLE}.destination_country ;;
  }

  dimension: destination_id {
    type: string
    sql: ${TABLE}.destination_id ;;
  }

  dimension: duration_days {
    type: number
    sql: ${TABLE}.duration_days ;;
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

  dimension: goods {
    type: string
    sql: ${TABLE}.goods ;;
  }

  dimension: goods_category {
    type: string
    sql: ${TABLE}.goods_category ;;
  }

  dimension: goods_category_cleaned {
    type: string
    sql: ${TABLE}.goods_category_cleaned ;;
  }

  dimension: has_stopped {
    type: yesno
    sql: ${TABLE}.has_stopped ;;
  }

  dimension: identifiers {
    type: string
    sql: ${TABLE}.identifiers ;;
  }

  dimension: insured_value_id {
    type: string
    sql: ${TABLE}.insured_value_id ;;
  }

  dimension: name {
    type: string
    sql: ${TABLE}.name ;;
  }

  dimension: name_cleaned {
    type: string
    sql: ${TABLE}.name_cleaned ;;
  }

  dimension: origin {
    type: string
    sql: ${TABLE}.origin ;;
  }

  dimension: origin_country {
    type: string
    sql: ${TABLE}.origin_country ;;
  }

  dimension: origin_id {
    type: string
    sql: ${TABLE}.origin_id ;;
  }

  dimension: start {
    type: number
    sql: ${TABLE}.`start` ;;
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

  dimension: start_hour_utc {
    type: number
    sql: ${TABLE}.start_hour_utc ;;
  }

  dimension: stop {
    type: number
    sql: ${TABLE}.stop ;;
  }

  dimension: stop_hour_utc {
    type: number
    sql: ${TABLE}.stop_hour_utc ;;
  }

  dimension: stopped_by_gateway {
    type: yesno
    sql: ${TABLE}.stopped_by_gateway ;;
  }

  dimension_group: updated {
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
    sql: ${TABLE}.updated_at ;;
  }

  measure: count {
    type: count
    drill_fields: [id, company_name, name]
  }
}
