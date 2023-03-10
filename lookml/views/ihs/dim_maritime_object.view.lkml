view: dim_maritime_object {
  sql_table_name: insurance.dim_maritime_object ;;
  suggestions: yes

  dimension: maritime_object_key {
    primary_key: yes
    hidden: yes
    type: number
    sql: ${TABLE}.maritime_object_key ;;
  }

  dimension: mmsi {
    type: number
    sql: ${TABLE}.mmsi ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
