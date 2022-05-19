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
}
