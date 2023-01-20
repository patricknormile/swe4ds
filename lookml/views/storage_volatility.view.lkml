view: storage_volatility {
  sql_table_name: `parsyl`.`prod_gold`.`storage_volatility` ;;
  drill_fields: [id]
  suggestions: yes

  dimension: id {
    primary_key: yes
    type: number
    sql: ${TABLE}.id ;;
  }

  dimension: container_id {
    type: string
    sql: ${TABLE}.container_id ;;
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

  dimension: weekly_perc_change_avg_temp {
    type: number
    sql: ${TABLE}.weekly_perc_change_avg_temp ;;
  }

  dimension: weekly_perc_change_max_temp {
    type: number
    sql: ${TABLE}.weekly_perc_change_max_temp ;;
  }

  dimension: weekly_perc_change_min_temp {
    type: number
    sql: ${TABLE}.weekly_perc_change_min_temp ;;
  }

  dimension: weekly_rating {
    type: number
    sql: ${TABLE}.weekly_rating ;;
  }

  measure: count {
    type: count
    drill_fields: [id]
  }
}
