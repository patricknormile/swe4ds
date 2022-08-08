view: data_density_shipment_counts {
  sql_table_name: dbt_flierheimer_silver.data_density_shipment_counts ;;
  suggestions: yes

  dimension: qual_level {
    type: string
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
    sql: ${shipment_count_dim} ;;
    sql_distinct_key: ${shipment_count_dim} ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
