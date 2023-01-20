view: data_density_shipment_counts {
  sql_table_name: `parsyl`.`prod_gold`.`data_density_shipment_count` ;;
  suggestions: yes
  label: "Shipment Data Density Funnel"

  dimension: qual_level {
    type: string
    label: "Context Data Completeness"
    sql: ${TABLE}.qual_level ;;
    primary_key: yes
  }

  dimension: shipment_count_dim {
    type: number
    sql: ${TABLE}.shipment_count ;;
    hidden: yes
  }

  measure: shipment_count {
    type: sum_distinct
    label: "Shipment Count"
    sql: ${shipment_count_dim} ;;
    sql_distinct_key: ${qual_level} ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
