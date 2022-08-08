view: data_density_shipment_counts {
  sql_table_name: dbt_flierheimer_silver.data_density_shipment_counts ;;
  suggestions: yes

  dimension: qual_level {
    type: string
    sql: ${TABLE}.qual_level ;;
  }

  dimension: shipment_count {
    type: number
    sql: ${TABLE}.shipment_count ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
