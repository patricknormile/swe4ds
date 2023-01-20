view: shipment_history {
  sql_table_name: `parsyl`.`prod_silver`.shipment_history ;;
  suggestions: no

  dimension: prim_key {
    type: string
    hidden: yes
    primary_key: yes
    sql: concat(${shipment_id}, ${start}, ${stop}, ${created_date} ;;
  }

  dimension: client_id {
    type: string
    sql: ${TABLE}.client_id ;;
  }

  dimension_group: created {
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
    sql: ${TABLE}.created_at ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: gateway_id {
    type: string
    sql: ${TABLE}.gateway_id ;;
  }

  dimension: shipment_id {
    type: string
    sql: ${TABLE}.shipment_id ;;
  }

  dimension: start {
    type: number
    sql: ${TABLE}.`start` ;;
  }

  dimension: stop {
    type: number
    sql: ${TABLE}.stop ;;
  }

  dimension: stop_reason {
    type: string
    sql: ${TABLE}.stop_reason ;;
  }

  dimension: user_id {
    type: string
    sql: ${TABLE}.user_id ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
