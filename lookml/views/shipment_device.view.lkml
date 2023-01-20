view: shipment_device {
  sql_table_name: `parsyl`.`prod_silver`.shipment_device ;;
  suggestions: no

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: shipment_id {
    type: string
    sql: ${TABLE}.shipment_id ;;
  }

  dimension: primary_key {
    primary_key: yes
    sql: CONCAT(${TABLE}.device_id, ${TABLE}.shipment_id) ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
