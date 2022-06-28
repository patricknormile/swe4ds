view: storage_volatility {
  sql_table_name: dbt_flierheimer_gold.storage_volatility ;;
  drill_fields: [id]
  suggestions: no

  dimension: id {
    primary_key: yes
    hidden: yes
    type: number
    sql: ${TABLE}.id ;;
  }

  dimension: container_id {
    type: string
    sql: ${TABLE}.container_id ;;
  }

  dimension: daily_perc_change_avg_temp {
    type: number
    sql: ${TABLE}.daily_perc_change_avg_temp ;;
  }

  dimension: daily_perc_change_max_temp {
    type: number
    sql: ${TABLE}.daily_perc_change_max_temp ;;
  }

  dimension: daily_perc_change_min_temp {
    type: number
    sql: ${TABLE}.daily_perc_change_min_temp ;;
  }

  dimension: daily_rating {
    type: string
    sql: ${TABLE}.daily_rating ;;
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
    drill_fields: [id]
  }
}
