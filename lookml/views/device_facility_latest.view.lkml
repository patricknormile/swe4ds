view: device_facility_latest {
  sql_table_name: `parsyl`.`prod_silver`.device_facility_latest ;;
  suggestions: yes

  dimension_group: arrived {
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
    sql: ${TABLE}.arrived_at ;;
  }

  dimension: device_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.device_id ;;
  }

  dimension: place_id {
    type: string
    sql: ${TABLE}.place_id ;;
  }

  dimension: set_at_fulfillment {
    type: yesno
    sql: ${TABLE}.set_at_fulfillment ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
