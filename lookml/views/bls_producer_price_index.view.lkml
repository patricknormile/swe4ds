view: bls_producer_price_index {
  sql_table_name: prod_silver.bls_producer_price_index ;;
  suggestions: yes

  measure: adjusted_index_value {
    type: average
    sql: ${TABLE}.adjusted_index_value ;;
  }

  dimension: group_name {
    type: string
    sql: ${TABLE}.group_name ;;
  }

  dimension: hierarchy_level {
    type: number
    sql: ${TABLE}.hierarchy_level ;;
  }

  dimension: item_name {
    type: string
    sql: ${TABLE}.item_name ;;
  }

  dimension: item_name_level_1 {
    type: string
    sql: ${TABLE}.item_name_level_1 ;;
  }

  dimension: item_name_level_2 {
    type: string
    sql: ${TABLE}.item_name_level_2 ;;
  }

  dimension: item_name_level_4 {
    type: string
    sql: ${TABLE}.item_name_level_4 ;;
  }

  dimension: item_name_level_6 {
    type: string
    sql: ${TABLE}.item_name_level_6 ;;
  }

  dimension: item_name_level_8 {
    type: string
    sql: ${TABLE}.item_name_level_8 ;;
  }

  dimension: ref_index_value {
    type: number
    sql: ${TABLE}.ref_index_value ;;
  }

  dimension_group: year_month {
    type: time
    timeframes: [
      raw,
      month,
      quarter,
      year
    ]
    convert_tz: no
    datatype: date
    sql: ${TABLE}.year_month ;;
  }

  measure: count {
    type: count
    drill_fields: [year_month_raw, group_name, item_name]
  }
}
