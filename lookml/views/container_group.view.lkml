view: container_group {
  sql_table_name: dbt_flierheimer_silver.container_group ;;
  suggestions: yes
  label: "Container Groupings"

  dimension: company_id {
    type: string
    sql: ${TABLE}.company_id ;;
  }

  dimension: container_description {
    type: string
    sql: ${TABLE}.container_description ;;
  }

  dimension: container_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.container_id ;;
  }

  dimension: location_id {
    type: string
    sql: ${TABLE}.location_id ;;
  }

  dimension: container_name {
    type: string
    sql: ${TABLE}.container_name ;;
  }

  dimension: container_type {
    type: string
    sql: ${TABLE}.container_type ;;
  }

  dimension: group1_description {
    type: string
    sql: ${TABLE}.group1_description ;;
  }

  dimension: group1_id {
    type: string
    sql: ${TABLE}.group1_id ;;
  }

  dimension: group1_name {
    type: string
    sql: ${TABLE}.group1_name ;;
  }

  dimension: group1_type {
    type: string
    sql: ${TABLE}.group1_type ;;
  }

  dimension: group2_description {
    type: string
    sql: ${TABLE}.group2_description ;;
  }

  dimension: group2_id {
    type: string
    sql: ${TABLE}.group2_id ;;
  }

  dimension: group2_name {
    type: string
    sql: ${TABLE}.group2_name ;;
  }

  dimension: group2_type {
    type: string
    sql: ${TABLE}.group2_type ;;
  }

  dimension: group3_description {
    type: string
    sql: ${TABLE}.group3_description ;;
  }

  dimension: group3_id {
    type: string
    sql: ${TABLE}.group3_id ;;
  }

  dimension: group3_name {
    type: string
    sql: ${TABLE}.group3_name ;;
  }

  dimension: group3_type {
    type: string
    sql: ${TABLE}.group3_type ;;
  }

  measure: count {
    type: count
    drill_fields: [container_name, group1_name, group2_name, group3_name]
  }
}
