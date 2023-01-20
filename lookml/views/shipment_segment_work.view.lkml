view: shipment_segment_work {
  sql_table_name: `parsyl`.`prod_silver`.shipment_segment_alarms ;;
  suggestions: no

  dimension: prim_key {
    type: string
    hidden: yes
    sql: concat(${shipment_id},${device_id},${exc_start_date_raw},${excursion_timing}) ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension_group: exc_start_date {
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
    sql: ${TABLE}.exc_start_date_time ;;
  }

  dimension: excursion_timing {
    type: string
    sql: ${TABLE}.excursion_timing ;;
  }

  dimension: severity {
    type: number
    sql: ${TABLE}.severity ;;
  }

  dimension: shipment_id {
    type: string
    sql: ${TABLE}.shipment_id ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
