view: arm_chile_peru_lhf_technical_rate {
  sql_table_name: prod_silver.arm_chile_peru_lhf_technical_rate ;;
  drill_fields: [id]
  suggestions: yes

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: est_price_per_container {

    type: number
    sql: ${TABLE}.est_price_per_container ;;
  }

  dimension: exp_up_to_deductible {
    type: number
    sql: ${TABLE}.exp_up_to_deductible ;;
  }

  dimension: exp_up_to_limit {
    type: number
    sql: ${TABLE}.exp_up_to_limit ;;
  }

  dimension: expected_claim_per_container {
    type: number
    sql: ${TABLE}.expected_claim_per_container ;;
  }

  dimension: expected_claim_severity {
    type: number
    sql: ${TABLE}.expected_claim_severity ;;
  }

  dimension: expected_loss_size {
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
