view: shipment_scoring {
  sql_table_name: `parsyl`.`prod_gold`.`shipment_scoring` ;;
  suggestions: no

  dimension: main_severity {
    type: number
    sql: ${TABLE}.main_severity ;;
  }

  dimension: shipment_id {
    primary_key: yes
    type: string
    sql: ${TABLE}.shipment_id ;;
  }

  measure: main_severity_measure {
    type: average_distinct
    sql_distinct_key: ${shipment_id} ;;
    sql: ${TABLE}.main_severity ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
