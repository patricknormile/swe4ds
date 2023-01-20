view: arm_chile_peru_lhf_technical_rate {
  sql_table_name: `parsyl`.`prod_silver`.arm_chile_peru_lhf_technical_rate ;;
  drill_fields: [id]
  suggestions: yes

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: est_price_per_container {
    label: "Average Container Price"
    type: number
    sql: ${TABLE}.est_price_per_container ;;
  }

  dimension: expected_claim_per_container {
    label: "Expected Claim Per Container"
    type: number
    sql: ${TABLE}.expected_claim_per_container ;;
  }

  dimension: expected_claim_severity {
    label: "Expected Insurer Loss Per Container"
    type: number
    sql: ${TABLE}.expected_claim_severity ;;
  }

  dimension: expected_loss_size {
    label: "Expected Loss Given Loss"
    type: number
    sql: ${TABLE}.expected_loss_size ;;
  }

  dimension: frequency {
    type: number
    sql: ${TABLE}.frequency ;;
  }

  dimension: per_container_claim_rate {
    type: number
    sql: ${TABLE}.per_container_claim_rate ;;
  }

  dimension: per_container_premium_rate {
    type: number
    sql: ${TABLE}.per_container_premium_rate ;;
  }

  dimension: pod_region {
    label: "POD Region"
    type: string
    sql: ${TABLE}.pod_region ;;
  }

  dimension: policy_deductible {
    type: number
    sql: ${TABLE}.policy_deductible ;;
  }

  dimension: policy_limit {
    type: number
    sql: ${TABLE}.policy_limit ;;
  }

  dimension: product {
    type: string
    sql: ${TABLE}.product ;;
  }

}
