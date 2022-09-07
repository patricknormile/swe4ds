view: container {
  sql_table_name: prod_silver.container ;;
  drill_fields: [id]
  suggestions: yes
  label: "Container/Storage Asset Info"

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: company_id {
    type: string
    sql: ${TABLE}.company_id ;;
  }

  dimension_group: created {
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
    sql: ${TABLE}.created_at ;;
  }

  dimension: description {
    type: string
    sql: ${TABLE}.description ;;
  }

  dimension: group_id {
    type: string
    sql: ${TABLE}.group_id ;;
  }

  dimension: make {
    type: string
    sql: ${TABLE}.make ;;
  }

  dimension: model {
    type: string
    sql: ${TABLE}.model ;;
  }

  dimension: name {
    type: string
    sql: ${TABLE}.name ;;
  }

  dimension: power_source {
    type: string
    sql: ${TABLE}.power_source ;;
  }

  dimension: serial {
    type: string
    sql: ${TABLE}.serial ;;
  }

  dimension: type {
    type: string
    hidden: yes
    sql: ${TABLE}.type ;;
  }

  dimension: type_normalized {
    type: string
    sql: ${TABLE}.type_normalized ;;
  }

  dimension: updated_at {
    type: string
    sql: ${TABLE}.updated_at ;;
  }

  dimension: container_commodity {
    type: string
    sql: ${TABLE}.container_commodity ;;
  }

  dimension: container_location {
    type: string
    sql: ${TABLE}.container_location ;;
  }

  dimension: goods_category {
    type: string
    sql: ${TABLE}.goods_category ;;
  }

  dimension: country_state {
    type: string
    sql: ${TABLE}.country_state ;;
  }

  dimension: monitoring_time_months_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.monitoring_time_months;;
  }

  measure: monitoring_time_months {
    type: sum_distinct
    sql_distinct_key: ${id} ;;
    sql: ${monitoring_time_months_dim} ;;
  }

  dimension: monitoring_time_weeks_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.monitoring_time_weeks;;
  }

  measure: monitoring_time_weeks {
    type: sum_distinct
    sql_distinct_key: ${id} ;;
    sql: ${monitoring_time_weeks_dim} ;;}

  dimension: monitoring_time_days_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.monitoring_time_days;;
  }

  measure: monitoring_time_days {
    type: sum_distinct
    sql_distinct_key: ${id} ;;
    sql: ${monitoring_time_days_dim} ;;}

  measure: has_data {
    type: yesno
    sql: ${TABLE}.has_data ;;
  }

}
