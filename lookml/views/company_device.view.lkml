view: company_device {
  sql_table_name: `parsyl`.`prod_silver`.company_device ;;
  suggestions: no

  dimension: company_id {
    type: string
    sql: ${TABLE}.company_id ;;
  }

  dimension: device_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.device_id ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
