view: action__action_resolution {
  sql_table_name: `parsyl`.`prod_silver`.action__action_resolution ;;
  suggestions: no

  dimension: action_id {
    type: string
    sql: ${TABLE}.action_id ;;
  }

  dimension: action_resolution_id {
    type: string
    sql: ${TABLE}.action_resolution_id ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
