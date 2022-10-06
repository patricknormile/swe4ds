view: new_model {
  sql_table_name: prod_silver.new_model ;;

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
