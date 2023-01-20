view: light_excursion {
  sql_table_name: `parsyl`.`prod_silver`.light_excursion ;;
  suggestions: no
  label: "Excursions - Light"

  dimension: device_id {
    hidden: yes
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: elapsed_exc_days {
    type: number
    sql: ${TABLE}.elapsed_exc_days ;;
  }

  dimension: elapsed_exc_min {
    type: number
    sql: ${TABLE}.elapsed_exc_min ;;
  }

  dimension_group: exc_start_date {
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
    sql: ${TABLE}.exc_start_date_time ;;
  }

  dimension: exc_start_month {
    hidden: yes
    type: number
    sql: ${TABLE}.exc_start_month ;;
  }

  dimension: exc_start_month_name {
    hidden: yes
    type: string
    sql: ${TABLE}.exc_start_month_name ;;
  }

  dimension: exc_start_year {
    hidden: yes
    type: number
    sql: ${TABLE}.exc_start_year ;;
  }

  dimension_group: exc_stop_date {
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
    sql: ${TABLE}.exc_stop_date_time ;;
  }

  dimension: light_exc_id {
    primary_key: yes
    type: string
    sql: ${TABLE}.light_exc_id ;;
  }

  dimension: lumens {
    type: number
    sql: ${TABLE}.lumens ;;
  }

  dimension: polarity {
    type: string
    sql: case when ${TABLE}.polarity THEN 'above' ELSE 'below' END;;
  }

  dimension: threshold {
    type: number
    sql: ${TABLE}.threshold ;;
  }

  measure: count {
    type: count
    drill_fields: [device_id]
  }
}
