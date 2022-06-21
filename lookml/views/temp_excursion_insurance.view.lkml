view: temp_excursion_insurance {
  sql_table_name: prod_silver.temp_excursion_insurance ;;
  suggestions: yes

  dimension: degree_minutes {
    type: number
    sql: ${TABLE}.degree_minutes ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: polarity_string {
    type: string
    sql: ${TABLE}.polarity_string ;;
  }

  dimension: elapsed_exc_days {
    type: number
    sql: ${TABLE}.elapsed_exc_days ;;
  }

  measure: avg_elapsed_exc_days {
    label: "Average Elapsed Excursion Days"
    type: average
    value_format: "0.###"
    sql: ${elapsed_exc_days} ;;
  }

  dimension: elapsed_exc_min {
    type: number
    sql: ${TABLE}.elapsed_exc_min ;;
  }

  measure: avg_elapsed_exc_min {
    label: "Elapsed Excursion Minutes"
    type: average
    value_format: "0.###"
    sql: ${elapsed_exc_min} ;;
  }

  measure: sum_elapsed_exc_min {
    label: "Total Elapsed Excursion Minutes"
    hidden: yes
    type: sum_distinct
    value_format: "0.###"
    sql_distinct_key: ${device_id} ;;
    sql: ${elapsed_exc_min} ;;
  }

  dimension: exc_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.exc_id ;;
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

  dimension: polarity {
    type: yesno
    hidden: yes
    sql: ${TABLE}.polarity ;;
  }

  dimension: polarity_txt {
    type: string
    sql: case when ${polarity} = yes then 'above' when ${polarity} = no then 'below' end  ;;
  }

  dimension: severity {
    type: number
    sql: ${TABLE}.severity ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
