view: gavi_dos_storage_overall_2_8_time {
  sql_table_name: `parsyl`.`prod_gold`.`gavi_dos_storage_overall_2_8_time` ;;
  suggestions: yes
  label: "Time in 2-8C Temp Range: Storage"


  dimension: prim_key {
    type: string
    hidden: yes
    primary_key: yes
    sql: concat(${country_grant}, ${temp_range}, ${container_id}, ${temp_date}) ;;
  }


  dimension: company_id {
    type: string
    hidden: yes
    sql: ${TABLE}.company_id ;;
  }

  dimension: company_name {
    type: string
    hidden: yes
    sql: ${TABLE}.company_name ;;
  }

  dimension: container_id {
    type: string
    sql: ${TABLE}.container_id ;;
  }

  dimension: container_name {
    type: string
    sql: ${TABLE}.container_name ;;
  }

  dimension: container_type {
    type: string
    sql: ${TABLE}.container_type ;;
  }

  dimension: country_grant {
    type: string
    sql: ${TABLE}.country_grant ;;
  }

  dimension: created_at {
    type: string
    hidden: yes
    sql: ${TABLE}.created_at ;;
  }

  dimension: days_in_range_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.days_in_range ;;
  }

  measure: days_in_range {
    type: sum_distinct
    sql_distinct_key: ${prim_key} ;;
    sql: ${days_in_range_dim} ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: group1_name {
    type: string
    sql: ${TABLE}.group1_name ;;
  }

  dimension: group1_type {
    type: string
    sql: ${TABLE}.group1_type ;;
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

  dimension: group3_name {
    type: string
    sql: ${TABLE}.group3_name ;;
  }

  dimension: group3_type {
    type: string
    sql: ${TABLE}.group3_type ;;
  }

  dimension: hours_in_range_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.hours_in_range ;;
  }

  measure: hours_in_range {
    type: sum_distinct
    sql_distinct_key: ${prim_key} ;;
    sql: ${hours_in_range_dim} ;;
  }

  dimension: mins_in_range_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.mins_in_range ;;
  }

  measure: mins_in_range {
    type: sum_distinct
    sql_distinct_key: ${prim_key} ;;
    sql: ${mins_in_range_dim} ;;
  }

  dimension_group: temp {
    type: time
    label: "Temp Date"
    timeframes: [
      raw,
      date,
      week,
      month,
      quarter,
      year
    ]
    convert_tz: no
    datatype: date
    sql: ${TABLE}.recorded_at ;;
  }

  dimension: temp_range {
    label: "Temperature Range"
    type: string
    sql: ${TABLE}.temp_range ;;
  }

  dimension: weeks_in_range {
    type: number
    hidden: yes
    sql: ${TABLE}.weeks_in_range ;;
  }

  measure: count {
    type: count
    drill_fields: [company_name, container_name, group1_name, group2_name, group3_name]
  }
}
