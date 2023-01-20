view: avg_exc_per_dev_cnt {
  derived_table: {
    sql: select
          container_id,
          exc_start_date_time,
          severity,
          count(exc_id)/count(distinct device_id) exc_per_dev,
          case when count(exc_id)/count(distinct device_id) > 0.5 then 1 else 0 end exc_bool
        from
          `parsyl`.`prod_silver`.temp_exc_info_storage
        group by container_id, exc_start_date_time, severity;;
  }

  dimension: prim_key {
    type: string
    hidden: yes
    primary_key: yes
    sql: concat(${TABLE}.container_id, ${TABLE}.severity, ${TABLE}.exc_start_date_time) ;;
  }

  dimension: container_id {
    type: string
    sql: ${TABLE}.container_id ;;
  }

  dimension_group: exc_start_date {
    type: time
    convert_tz: no
    timeframes: [raw,
      time,
      date,
      week,
      month,
      quarter,
      year]
    sql: ${TABLE}.exc_start_date_time ;;
  }

  dimension: severity {
    type: number
    sql: ${TABLE}.severity ;;
  }

  measure: exc_per_dev {
    type: average_distinct
    sql_distinct_key: ${prim_key} ;;
    sql: ${TABLE}.exc_per_dev ;;
  }

  dimension: exc_bool {
    type: number
    sql: ${TABLE}.exc_bool ;;
  }
}
