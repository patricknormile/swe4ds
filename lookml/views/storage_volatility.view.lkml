view: storage_volatility {
  sql_table_name: dbt_flierheimer_gold.storage_volatility ;;
  drill_fields: [id]
  suggestions: no

  dimension: id {
    primary_key: yes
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

  dimension: daily_rating_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.daily_rating ;;
  }

  measure: average_daily_rating {
    type: average_distinct
    sql: ${daily_rating_dim}  ;;
    sql_distinct_key: ${id} ;;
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
