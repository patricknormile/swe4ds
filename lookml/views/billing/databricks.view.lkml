view: billing_databricks {
  sql_table_name: `parsyl`.`prod_silver_billing`.databricks ;;
  suggestions: yes

  dimension: cluster {
    type: string
    sql: ${TABLE}.cluster ;;
  }

  dimension: cluster_node_type {
    type: string
    sql: ${TABLE}.cluster_node_type ;;
  }

  dimension: dbu_price_cents {
    type: number
    sql: ${TABLE}.dbu_price_cents ;;
  }

  dimension: dbus {
    type: number
    sql: ${TABLE}.dbus ;;
  }

  dimension: machine_hours {
    type: number
    sql: ${TABLE}.machine_hours ;;
  }

  dimension: cluster_class {
    type: string
    sql: ${TABLE}.cluster_class ;;
  }

  dimension: sku {
    type: string
    sql: ${TABLE}.sku ;;
  }

  dimension: workload {
    type: string
    sql: ${TABLE}.workload ;;
  }

  dimension: cost_cents {
    type: number
    sql: ${TABLE}.cost_cents ;;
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

  measure: count {
    type: count
    drill_fields: [cluster]
  }

  measure: average_runtime {
    type: average
    sql: ${TABLE}.machine_hours ;;
  }

  measure: total_runtime {
    type: sum
    sql: ${TABLE}.machine_hours ;;
    drill_fields: [cluster, cluster_class]
  }

  measure: total_cost {
    type: sum
    sql: ${TABLE}.cost_cents ;;
    drill_fields: [cluster, cluster_class]
  }
}
