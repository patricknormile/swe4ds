view: fct_port_call {
  sql_table_name: insurance.fct_port_call ;;
  label: "Port Calls"
  suggestions: no

  # Primary Key

  dimension: port_call_key {
    primary_key: yes
    type: number
    sql: ${TABLE}.port_call_key ;;
  }

  # Foreign Keys

  dimension: locality_key {
    type: number
    sql: ${TABLE}.locality_key ;;
  }

  dimension: maritime_port_key {
    type: number
    sql: ${TABLE}.maritime_port_key ;;
  }

  dimension: maritime_vessel_key {
    type: number
    sql: ${TABLE}.maritime_vessel_key ;;
  }

  dimension: port_call_profile_key {
    type: number
    sql: ${TABLE}.port_call_profile_key ;;
  }

# Timestamps

  dimension_group: arrival_date_full {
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
    sql: ${TABLE}.arrival_date_full ;;
  }

  dimension_group: eta {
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
    sql: ${TABLE}.eta ;;
  }

  dimension_group: sail_date_full {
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
    sql: ${TABLE}.sail_date_full ;;
  }

  # Facts

  dimension: arrival_draught {
    type: number
    sql: ${TABLE}.arrival_draught ;;
  }

  dimension: departure_draught {
    type: number
    sql: ${TABLE}.departure_draught ;;
  }

  dimension: hours_in_port {
    type: number
    sql: ${TABLE}.hours_in_port ;;
  }

  # Measures

  measure: count {
    type: count
    drill_fields: []
  }

  measure: avg_arrival_draught {
    type: average
    sql: ${TABLE}.arrival_draught ;;
  }

  measure: min_avg_arrival_draught {
    type: min
    sql: ${TABLE}.arrival_draught ;;
  }

  measure: max_avg_arrival_draught {
    type: max
    sql: ${TABLE}.arrival_draught ;;
  }

  measure: avg_departure_draught {
    type: average
    sql: ${TABLE}.departure_draught ;;
  }

  measure: min_avg_departure_draught {
    type: min
    sql: ${TABLE}.departure_draught ;;
  }

  measure: max_avg_departure_draught {
    type: max
    sql: ${TABLE}.departure_draught ;;
  }

  measure: total_hours_in_port {
    type: sum
    sql: ${TABLE}.hours_in_port ;;
  }

  measure: avg_hours_in_port {
    type: average
    sql: ${TABLE}.hours_in_port ;;
  }
}
