view: deprecate_me {
  sql_table_name: prod_silver.deprecate_me ;;

  dimension: col0 {
    primary_key: yes
    type: string
    sql: ${TABLE}.col0 ;;
  }

  measure: count {
    type: count
    drill_fields: [col0]
  }
}
