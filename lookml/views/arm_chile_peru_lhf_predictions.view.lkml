view: arm_chile_peru_lhf_predictions {
  sql_table_name: `parsyl`.`prod_silver`.arm_chile_peru_lhf_predictions ;;
  suggestions: yes


  dimension: prim_key {
    type: string
    hidden: yes
    primary_key: yes
    sql: concat(${product}, ${pod_region}, ${row_id} ;;
  }


  dimension: atmosphere_control {
    type: string
    sql: ${TABLE}.atmosphere_control ;;
  }

  dimension: container_40ft {
    type: number
    sql: ${TABLE}.container_40ft ;;
  }

  dimension: container_type {
    type: string
    sql: ${TABLE}.container_type ;;
  }

  dimension: direct_or_transhipment {
    type: number
    sql: ${TABLE}.direct_or_transhipment ;;
  }

  dimension_group: pod_eta {
    type: time
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.pod_eta ;;
  }

  dimension: pod_region {
    type: string
    sql: ${TABLE}.pod_region ;;
  }

  dimension_group: pol_etd {
    type: time
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.pol_etd ;;
  }

  dimension: predicted_loss_rate_dim {
    type: number
    sql: ${TABLE}.predicted_loss_rate ;;
  }

  dimension: predicted_loss_rate_blended {
    type: number
    sql: ${TABLE}.predicted_loss_rate_blended ;;
  }

  measure: 25_perc_predicted_loss_rate {
    type: number
    value_format: "0.###"
    sql: percentile(${TABLE}.predicted_loss_rate, 0.25) ;;
  }

  measure: median_predicted_loss_rate {
    type: number
    value_format: "0.###"
    sql:percentile(${TABLE}.predicted_loss_rate, 0.50) ;;
  }

  measure: 75_perc_predicted_loss_rate {
    type: number
    value_format: "0.###"
    sql: percentile(${TABLE}.predicted_loss_rate, 0.75) ;;
  }

  measure: 25_perc_predicted_loss_rate_blended {
    type: number
    value_format: "0.###"
    sql: percentile(${TABLE}.predicted_loss_rate_blended, 0.25) ;;
  }

  measure: median_predicted_loss_rate_blended {
    type: number
    value_format: "0.###"
    sql:percentile(${TABLE}.predicted_loss_rate_blended, 0.50) ;;
  }

  measure: 75_perc_predicted_loss_rate_blended {
    type: number
    value_format: "0.###"
    sql: percentile(${TABLE}.predicted_loss_rate_blended, 0.75) ;;
  }

  dimension: product {
    type: string
    sql: ${TABLE}.product ;;
  }

  dimension: row_id {
    type: number
    sql: ${TABLE}.row_id ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
