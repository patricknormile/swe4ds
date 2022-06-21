view: shipment_scoring {
  sql_table_name: dbt_flierheimer_gold.shipment_scoring ;;
  suggestions: no

  dimension: main_severity {
    type: number
    sql: ${TABLE}.main_severity ;;
  }

  dimension: shipment_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.shipment_id ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
