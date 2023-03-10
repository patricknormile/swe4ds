view: dim_ais_movement_profile {
  sql_table_name: insurance.dim_ais_movement_profile ;;
  suggestions: no

  dimension: ais_movement_profile_key {
    primary_key: yes
    hidden: yes
    type: number
    sql: ${TABLE}.ais_movement_profile_key ;;
  }

  dimension: additional_info {
    type: string
    sql: ${TABLE}.additional_info ;;
  }

  dimension: move_status {
    type: string
    sql: ${TABLE}.move_status ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
