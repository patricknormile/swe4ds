view: deprecate_a_column {
  sql_table_name: prod_silver.deprecate_a_column ;;

  dimension: good_col {
    primary_key: yes
    type: string
    sql: ${TABLE}.good_col ;;
  }

  dimension: bad_col {
    type: string
    hidden: yes
    tags: ["deprecated"]
    sql: ${TABLE}.renamed_col ;;
  }

  dimension: renamed_col {
    type: string
    sql: ${TABLE}.renamed_col ;;
  }

  measure: count {
    type: count
    drill_fields: [good_col, renamed_col]
  }
}
