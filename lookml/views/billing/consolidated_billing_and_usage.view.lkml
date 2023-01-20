view: consolidated_billing_and_usage {
  label: "All Line Items"
  sql_table_name: `parsyl`.`prod_gold_billing`.`consolidated_billing_and_usage` ;;
  suggestions: no

  dimension: vendor {
    type: string
    sql: ${TABLE}.vendor ;;
    suggestable: yes
  }

  dimension: service {
    type: string
    sql: ${TABLE}.service ;;
    suggestable: yes
  }

  dimension: resource {
    type: string
    sql: ${TABLE}.resource ;;
  }

  dimension: operation {
    type: string
    sql: ${TABLE}.operation ;;
    suggestable: yes
  }

  dimension_group: timestamp {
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
    sql: ${TABLE}.`timestamp` ;;
  }

  dimension: unit_cost {
    type: number
    sql: ${TABLE}.unit_cost ;;
  }

  dimension: unit_quantity {
    type: string
    sql: ${TABLE}.unit_quantity ;;
  }

  dimension: unit_rate {
    type: string
    sql: ${TABLE}.unit_rate ;;
  }

  measure: count {
    type: count
    drill_fields: [vendor, service, operation]
  }

  measure: total_cost {
    type: sum
    sql: ${TABLE}.unit_cost ;;
    drill_fields: [vendor, service, operation]
  }

  measure: total_quantity {
    type: sum
    sql: ${TABLE}.unit_quantity ;;
    drill_fields: [vendor, service, operation]
  }

  measure: avg_rate {
    type: average
    sql: ${TABLE}.unit_rate ;;
    drill_fields: [vendor, service, operation]
  }
}
