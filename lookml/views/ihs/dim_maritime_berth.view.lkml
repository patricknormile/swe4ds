view: dim_maritime_berth {
  sql_table_name: insurance.dim_maritime_berth ;;
  suggestions: yes

  dimension: maritime_berth_key {
    primary_key: yes
    hidden: yes
    type: number
    sql: ${TABLE}.maritime_berth_key ;;
  }

  dimension: berth_id {
    type: number
    sql: ${TABLE}.berth_id ;;
  }

  dimension: maritime_berth_facility_type {
    type: string
    sql: ${TABLE}.maritime_berth_facility_type ;;
  }

  dimension: maritime_berth_latitude {
    type: number
    sql: ${TABLE}.maritime_berth_latitude ;;
  }

  dimension: maritime_berth_longitude {
    type: number
    sql: ${TABLE}.maritime_berth_longitude ;;
  }

  dimension: maritime_berth_name {
    type: string
    sql: ${TABLE}.maritime_berth_name ;;
  }

  dimension: maritime_berth_type {
    type: string
    sql: ${TABLE}.maritime_berth_type ;;
  }

  measure: count {
    type: count
    drill_fields: [maritime_berth_name]
  }
}
