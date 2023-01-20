view: data_density_container_counts_non_gh {
  sql_table_name: `parsyl`.`prod_gold`.`data_density_container_counts_non_gh` ;;
  suggestions: yes
  label: "Shipment Data Density Funnel"

  dimension: asset_count_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.asset_count ;;
  }

  measure: asset_count {
    type: sum_distinct
    label: "Storage Asset Count"
    sql: ${asset_count_dim} ;;
    sql_distinct_key: ${qual_level} ;;
  }

  dimension: qual_level {
    type: string
    label: "Context Data Completeness"
    sql: ${TABLE}.qual_level ;;
    primary_key: yes
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
