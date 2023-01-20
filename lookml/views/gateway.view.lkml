view: gateway {
  sql_table_name: `parsyl`.`prod_silver`.gateway ;;
  drill_fields: [id]
  suggestions: no

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: balena_id {
    type: string
    sql: ${TABLE}.balena_id ;;
  }

  dimension: cell_carrier {
    type: string
    sql: ${TABLE}.cell_carrier ;;
  }

  dimension: cell_modem_type {
    type: string
    sql: ${TABLE}.cell_modem_type ;;
  }

  dimension: company_id {
    type: string
    sql: ${TABLE}.company_id ;;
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

  dimension: location {
    type: string
    sql: ${TABLE}.location ;;
  }

  dimension: monitoring {
    type: yesno
    sql: ${TABLE}.monitoring ;;
  }

  dimension: name {
    type: string
    sql: ${TABLE}.name ;;
  }

  dimension: notes {
    type: string
    sql: ${TABLE}.notes ;;
  }

  dimension_group: pinged {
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
    sql: ${TABLE}.pinged_at ;;
  }

  dimension_group: returned {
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
    sql: ${TABLE}.returned_at ;;
  }

  dimension: serial_number {
    type: string
    sql: ${TABLE}.serial_number ;;
  }

  dimension_group: shipped {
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
    sql: ${TABLE}.shipped_at ;;
  }

  dimension: sim_id {
    type: string
    sql: ${TABLE}.sim_id ;;
  }

  dimension: waypoint_id {
    type: string
    sql: ${TABLE}.waypoint_id ;;
  }

  measure: count {
    type: count
    drill_fields: [id, name]
  }
}
