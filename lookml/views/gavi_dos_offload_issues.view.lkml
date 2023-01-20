view: gavi_dos_offload_issues {
  sql_table_name: `parsyl`.`prod_silver`.gavi_dos_offload_issues ;;
  suggestions: yes

  dimension: country_grant {
    type: string
    sql: ${TABLE}.country_grant ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
