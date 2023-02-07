view: device_container {
  sql_table_name: `parsyl`.`prod_silver`.device_container_latest ;;
  suggestions: yes
  label: "Device/Container Associations"

  dimension_group: associated {
    type: time
    convert_tz: no
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.associated_at ;;
  }

  dimension: container_id {
    type: string
    sql: ${TABLE}.container_id ;;
  }

  dimension: device_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.device_id ;;
  }

  dimension: disassociated_at {
    type: string
    sql: ${TABLE}.disassociated_at ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
