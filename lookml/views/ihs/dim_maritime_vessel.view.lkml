view: dim_maritime_vessel {
  sql_table_name: insurance.dim_maritime_vessel ;;
  suggestions: no

  dimension: maritime_vessel_key {
    primary_key: yes
    hidden: yes
    type: number
    sql: ${TABLE}.maritime_vessel_key ;;
  }

  dimension: imo {
    type: number
    sql: ${TABLE}.imo ;;
  }

  dimension: maritime_vessel_beam {
    type: number
    sql: ${TABLE}.maritime_vessel_beam ;;
  }

  dimension: maritime_vessel_call_sign {
    type: string
    sql: ${TABLE}.maritime_vessel_call_sign ;;
  }

  dimension: maritime_vessel_length {
    type: number
    sql: ${TABLE}.maritime_vessel_length ;;
  }

  dimension: maritime_vessel_name {
    type: string
    sql: ${TABLE}.maritime_vessel_name ;;
  }

  dimension: maritime_vessel_type {
    type: string
    sql: ${TABLE}.maritime_vessel_type ;;
  }

  measure: count {
    type: count
    drill_fields: [maritime_vessel_name]
  }
}
