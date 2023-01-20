view: avg_exc_per_dev {
  derived_table: {
    sql: select
  shipment_id,
  ship_end_date_time,
  severity,
  count(exc_id) / count(distinct device_id) exc_per_dev
from
  `parsyl`.`prod_silver`.temp_exc_info_shipments
where
    ship_end_date_time is not null
and severity is not null
and exc_id is not null
and device_id is not null
group by
  shipment_id,
  ship_end_date_time,
  severity;;
  }

  dimension: prim_key {
    type: string
    hidden: yes
    primary_key: yes
    sql: concat(${shipment_id}, ${severity}, ${ship_end_date_time} ;;
  }

  dimension: shipment_id {
    type: string
    sql:  ${TABLE}.shipment_id ;;
  }

  dimension_group: ship_end_date {
    type: time
    convert_tz: no
    timeframes: [raw,
      time,
      date,
      week,
      month,
      quarter,
      year]
    sql: ${TABLE}.ship_end_date_time ;;
  }

  dimension: severity {
    type: number
    sql: ${TABLE}.severity ;;
  }

  dimension: exc_type {
    type: string
    sql: ${TABLE}.exc_type ;;
  }

  measure: exc_per_dev  {
    type: average_distinct
    sql_distinct_key: ${prim_key};;
    sql: ${TABLE}.exc_per_dev ;;
  }

  dimension: alarm_bool {
    type: number
    sql: ${TABLE}.alarm_bool ;;
  }

  # measure: alarm_bool {
  #   type: average
  #   sql: ${alarm_bool_dim} ;;
  # }

 }
