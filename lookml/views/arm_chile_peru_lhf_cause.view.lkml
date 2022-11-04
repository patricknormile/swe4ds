view: arm_chile_peru_lhf_cause {
  sql_table_name: dbt_pnormile_silver.arm_chile_peru_lhf_cause ;;
  suggestions: yes

  dimension: probable_cause {
    type: string
    sql: ${TABLE}.probable_cause ;;
  }

  dimension: product {
    type: string
    sql: ${TABLE}.product ;;
  }

  dimension: status {
    type: string
    sql: ${TABLE}.status ;;
  }

  dimension: total_losses {
    type: number
    sql: ${TABLE}.total_losses ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
