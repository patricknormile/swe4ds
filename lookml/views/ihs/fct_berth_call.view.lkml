view: fct_berth_call {
  sql_table_name: insurance.fct_berth_call ;;
  label: "Berth Calls"
  suggestions: no

  # Primary Key

  dimension: berth_call_key {
    primary_key: yes
    type: number
    sql: ${TABLE}.berth_call_key ;;
  }

  # Foreign Keys

  dimension: locality_key {
    type: number
    sql: ${TABLE}.locality_key ;;
  }

  dimension: maritime_berth_key {
    type: number
    sql: ${TABLE}.maritime_berth_key ;;
  }

  dimension: maritime_object_key {
    type: number
    sql: ${TABLE}.maritime_object_key ;;
  }

  dimension: maritime_port_key {
    type: number
    sql: ${TABLE}.maritime_port_key ;;
  }

  dimension: maritime_terminal_key {
    type: number
    sql: ${TABLE}.maritime_terminal_key ;;
  }

  dimension: maritime_vessel_key {
    type: number
    sql: ${TABLE}.maritime_vessel_key ;;
  }

  # Timestamps

  dimension_group: arrival {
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
    sql: ${TABLE}.arrival_date ;;
  }

  dimension_group: departure {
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
    sql: ${TABLE}.departure_date ;;
  }

  # Facts

  dimension: arrival_draught {
    type: number
    sql: ${TABLE}.arrival_draught ;;
  }

  dimension: dead_weight {
    type: number
    sql: ${TABLE}.dead_weight ;;
  }

  dimension: departure_draught {
    type: number
    sql: ${TABLE}.departure_draught ;;
  }

  dimension: gross_tonnage {
    type: number
    sql: ${TABLE}.gross_tonnage ;;
  }

  dimension: maximum_draught {
    type: number
    sql: ${TABLE}.maximum_draught ;;
  }

  dimension: teu {
    type: number
    sql: ${TABLE}.teu ;;
  }

  # Measures

  measure: count {
    type: count
    drill_fields: []
  }
}
