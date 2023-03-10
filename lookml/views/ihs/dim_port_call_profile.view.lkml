view: dim_port_call_profile {
  sql_table_name: insurance.dim_port_call_profile ;;
  suggestions:yes

  dimension: port_call_profile_key {
    primary_key: yes
    hidden: yes
    type: number
    sql: ${TABLE}.port_call_profile_key ;;
  }

  dimension: destination {
    type: string
    sql: ${TABLE}.destination ;;
  }

  dimension: movement_type {
    type: string
    sql: ${TABLE}.movement_type ;;
  }

  dimension: movement_type_code {
    type: string
    sql: ${TABLE}.movement_type_code ;;
  }

  dimension: zone_name {
    type: string
    sql: ${TABLE}.zone_name ;;
  }

  measure: count {
    type: count
    drill_fields: [zone_name, destination, movement_type]
  }
}
