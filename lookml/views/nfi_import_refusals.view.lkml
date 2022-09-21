view: nfi_import_refusals {
  view_label: "NFI Import Refusals"
  sql_table_name: dbt_flierheimer_silver.nfi_import_refusals ;;
  suggestions: yes

  dimension: pk {
    label: "Primary Key"
    type: string
    primary_key: yes
  }

  dimension: manufacturer_country {
    type: string
    map_layer_name: countries
    sql: ${TABLE}.manufacturer_country ;;
  }

  dimension: manufacturer_name {
    type: string
    sql: ${TABLE}.manufacturer_name ;;
  }

  dimension: product_description {
    type: string
    sql: ${TABLE}.product_description ;;
  }

  dimension: reason {
    type: string
    sql: ${TABLE}.reason ;;
  }

  dimension: refusal_category {
    type: string
    sql: ${TABLE}.refusal_category ;;
  }

  dimension_group: refusal_date {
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
    sql: ${TABLE}.refusal_date  ;;
  }

  dimension: refusal_month_year {
    type: string
    sql: ${TABLE}.refusal_month_year ;;
  }

  dimension: refusing_country {
    type: string
    map_layer_name: countries
    sql: ${TABLE}.refusing_country ;;
  }

  dimension: seafood_category {
    type: string
    sql: case when ${TABLE}.seafood_category = "ff" then "finfish" when ${TABLE}.seafood_category = "c" then "crab" when ${TABLE}.seafood_category = "m" then "mollusk" when ${TABLE}.seafood_category = "s" then "shrimp" when ${TABLE}.seafood_category = "t" then "tuna" end  ;;
  }

  measure: count {
    type: count
    drill_fields: [manufacturer_name]
  }
}
