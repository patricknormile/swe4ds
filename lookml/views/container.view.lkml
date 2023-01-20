view: container {
  sql_table_name: `parsyl`.`prod_silver`.container ;;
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

  dimension: place_id {
    type: string
    sql: ${TABLE}.place_id ;;
  }

  # Deprecated
  dimension: group_id {
    type: string
    hidden: yes
    sql: ${TABLE}.place_id ;;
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
    sql: ${TABLE}.commodity ;;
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
    sql: timestampdiff(MONTH, ${TABLE}.created_at, now()) ;;
  }

  measure: monitoring_time_months {
    type: sum_distinct
    sql_distinct_key: ${id} ;;
    sql: ${monitoring_time_months_dim} ;;
  }

  dimension: monitoring_time_weeks_dim {
    type: number
    hidden: yes
    sql: timestampdiff(WEEK, ${TABLE}.created_at, now()) ;;
  }

  measure: monitoring_time_weeks {
    type: sum_distinct
    sql_distinct_key: ${id} ;;
    sql: ${monitoring_time_weeks_dim} ;;}

  dimension: monitoring_time_days_dim {
    type: number
    hidden: yes
    sql: timestampdiff(DAY, ${TABLE}.created_at, now()) ;;
  }

  # BEGIN Deprecated Fields

  dimension: group1_description {
    type: string
    hidden: yes
    sql: ${TABLE}.place1_description ;;
  }

  dimension: group1_id {
    type: string
    hidden: yes
    sql: ${TABLE}.place1_id ;;
  }

  dimension: group1_name {
    type: string
    hidden: yes
    sql: ${TABLE}.place1_name ;;
  }

  dimension: group1_type {
    type: string
    hidden: yes
    sql: ${TABLE}.place1_type ;;
  }

  dimension: group2_description {
    type: string
    hidden: yes
    sql: ${TABLE}.place2_description ;;
  }

  dimension: group2_id {
    type: string
    hidden: yes
    sql: ${TABLE}.place2_id ;;
  }

  dimension: group2_name {
    type: string
    hidden: yes
    sql: ${TABLE}.place2_name ;;
  }

  dimension: group2_type {
    type: string
    hidden: yes
    sql: ${TABLE}.place2_type ;;
  }

  dimension: group3_description {
    type: string
    hidden: yes
    sql: ${TABLE}.place3_description ;;
  }

  dimension: group3_id {
    type: string
    hidden: yes
    sql: ${TABLE}.place3_id ;;
  }

  dimension: group3_name {
    type: string
    hidden: yes
    sql: ${TABLE}.place3_name ;;
  }

  dimension: group3_type {
    type: string
    hidden: yes
    sql: ${TABLE}.place3_type ;;
  }

  dimension: has_data {
    type: yesno
    sql: ${TABLE}.has_data ;;
  }

  # END Deprecated Fields

  measure: monitoring_time_days {
    type: sum_distinct
    sql_distinct_key: ${id} ;;
    sql: ${monitoring_time_days_dim} ;;}



}
