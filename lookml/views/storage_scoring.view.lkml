view: storage_scoring {
  sql_table_name: `parsyl`.`prod_gold`.`storage_scoring` ;;
  suggestions: yes

  dimension: prim_key {
    type: string
    primary_key: yes
    hidden: yes
    sql: concat(${container_id},${device_id},${recorded_date}) ;;

  }

 dimension: container_id {
    type: string
    sql: ${TABLE}.container_id ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension_group: exc_start {
    type: time
    timeframes: [
      raw,
      date,
      week,
      month,
      quarter,
      year
    ]
    convert_tz: no
    datatype: date
    sql: ${TABLE}.exc_start_date ;;
  }

  dimension: main_severity {
    type: number
    sql: ${TABLE}.main_severity ;;
  }

  dimension_group: recorded {
    type: time
    timeframes: [
      raw,
      date,
      week,
      month,
      quarter,
      year
    ]
    convert_tz: no
    datatype: date
    sql: ${TABLE}.recorded_date ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
