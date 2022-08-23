view: data_density_container_counts_non_gh {
  sql_table_name: dbt_flierheimer_silver.data_density_container_counts_non_gh ;;
  suggestions: yes

  dimension: asset_count {
    type: number
    sql: ${TABLE}.asset_count ;;
  }

  dimension: qual_level {
    type: string
    sql: ${TABLE}.qual_level ;;
    primary_key: yes
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
