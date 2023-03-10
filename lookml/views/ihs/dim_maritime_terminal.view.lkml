view: dim_maritime_terminal {
  sql_table_name: insurance.dim_maritime_terminal ;;
  suggestions: yes

  dimension: maritime_terminal_key {
    primary_key: yes
    hidden: yes
    type: number
    sql: ${TABLE}.maritime_terminal_key ;;
  }

  dimension: maritime_terminal_name {
    type: string
    sql: ${TABLE}.maritime_terminal_name ;;
  }

  dimension: maritime_terminal_operator {
    type: string
    sql: ${TABLE}.maritime_terminal_operator ;;
  }

  dimension: terminal_id {
    type: number
    sql: ${TABLE}.terminal_id ;;
  }

  measure: count {
    type: count
    drill_fields: [maritime_terminal_name]
  }
}
