view: shipment_boolean_quals {
  sql_table_name: `parsyl`.`prod_gold`.`shipment_boolean_quals` ;;
  suggestions: yes

  dimension: has_conveyance {
    type: yesno
    sql: ${TABLE}.has_conveyance ;;
  }

  dimension: has_data {
    type: yesno
    sql: ${TABLE}.has_data ;;
  }

  dimension: has_destination {
    type: yesno
    sql: ${TABLE}.has_destination ;;
  }

  dimension: has_commodity {
    type: yesno
    sql: ${TABLE}.has_commodity ;;
  }

  dimension: has_origin {
    type: yesno
    sql: ${TABLE}.has_origin ;;
  }

  dimension: has_stop_correction {
    type: yesno
    sql: ${TABLE}.has_stop_correction ;;
  }

  dimension: has_start_time {
    type: yesno
    sql: ${TABLE}.has_start_time ;;
  }

  dimension: has_end_time {
    type: yesno
    sql: ${TABLE}.has_end_time ;;
  }

  dimension: shipment_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.shipment_id ;;
  }


  measure: count {
    type: count
    drill_fields: []
  }
}
