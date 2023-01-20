view: arm_chile_peru_lhf_confidence {
  sql_table_name: `parsyl`.`prod_silver`.arm_chile_peru_lhf_confidence ;;
  suggestions: yes

  dimension: confidence_pct {
    type: number
    sql: ${TABLE}.confidence_pct ;;
  }

  dimension: product {
    type: string
    sql: ${TABLE}.product ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
