view: dim_maritime_port {
  sql_table_name: insurance.dim_maritime_port ;;
  suggestions: yes

  dimension: maritime_port_key {
    primary_key: yes
    hidden: yes
    type: number
    sql: ${TABLE}.maritime_port_key ;;
  }

  dimension: maritime_port_country {
    type: string
    sql: ${TABLE}.maritime_port_country ;;
  }

  dimension: maritime_port_name {
    type: string
    sql: ${TABLE}.maritime_port_name ;;
  }

  dimension: port_id {
    type: string
    sql: ${TABLE}.port_id ;;
  }

  measure: count {
    type: count
    drill_fields: [maritime_port_name]
  }
}
