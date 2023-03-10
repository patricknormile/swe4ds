view: fct_ais_movement {
  sql_table_name: insurance.fct_ais_movement ;;
  label: "AIS Movements"
  suggestions: no

  # Primary Key

  dimension: ais_movement_key {
    primary_key: yes
    type: number
    sql: ${TABLE}.ais_movement_key ;;
  }

  # Foreign Keys

  dimension: ais_movement_profile_key {
    type: number
    sql: ${TABLE}.ais_movement_profile_key ;;
  }

  dimension: destination_key {
    type: number
    sql: ${TABLE}.destination_key ;;
  }

  dimension: locality_key {
    type: number
    sql: ${TABLE}.locality_key ;;
  }

  dimension: maritime_object_key {
    type: number
    sql: ${TABLE}.maritime_object_key ;;
  }

  dimension: maritime_vessel_key {
    type: number
    sql: ${TABLE}.maritime_vessel_key ;;
  }

  # Timestamps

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

  dimension_group: movement_date {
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
    sql: ${TABLE}.movement_date_time ;;
  }

  # Facts

  dimension: draught {
    type: number
    sql: ${TABLE}.draught ;;
  }

  dimension: heading {
    type: number
    sql: ${TABLE}.heading ;;
  }

  dimension: latitude {
    type: number
    sql: ${TABLE}.latitude ;;
  }

  dimension: longitude {
    type: number
    sql: ${TABLE}.longitude ;;
  }

  dimension: speed {
    type: number
    sql: ${TABLE}.speed ;;
  }

  # Measures

  measure: count {
    type: count
    drill_fields: []
  }

  measure: avg_speed {
    type: average
    sql: ${TABLE}.speed ;;
  }

  measure: max_speed {
    type: max
    sql: ${TABLE}.speed ;;
  }

  measure: min_speed {
    type: min
    sql: ${TABLE}.speed ;;
  }

  measure: avg_heading {
    type: average
    sql: ${TABLE}.heading ;;
  }
}
