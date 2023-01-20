view: temp_exc_info_storage {
  sql_table_name: `parsyl`.`prod_silver`.temp_exc_info_storage ;;
  suggestions: yes

  dimension: company_id {
    type: string
    hidden: yes
    sql: ${TABLE}.company_id ;;
  }

  dimension: company_name {
    type: string
    sql: ${TABLE}.company_name ;;
  }

  dimension: container_id {
    type: string
    sql: ${TABLE}.container_id ;;
  }

  dimension: created_at {
    type: string
    sql: ${TABLE}.created_at ;;
  }

  dimension: degree_minutes {
    type: number
    hidden: yes
    sql: ${TABLE}.degree_minutes ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: elapsed_exc_days {
    type: number
    hidden: yes
    sql: ${TABLE}.elapsed_exc_days ;;
  }

  dimension: elapsed_exc_min {
    type: number
    hidden: yes
    sql: ${TABLE}.elapsed_exc_min ;;
  }

  dimension: exc_id {
    type: string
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

  dimension: exc_start_month {
    type: number
    sql: ${TABLE}.exc_start_month ;;
  }

  dimension: exc_start_month_name {
    type: string
    sql: ${TABLE}.exc_start_month_name ;;
  }

  dimension: exc_start_year {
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

  dimension: severity {
    type: number
    sql: ${TABLE}.severity ;;
  }

  measure: count {
    type: count
    drill_fields: [company_name, exc_start_month_name]
  }
}
