view: gavi_dos_shipment_2_8_time {
  sql_table_name: `parsyl`.`prod_gold`.`gavi_dos_shipment_2_8_time` ;;
  drill_fields: [id]
  suggestions: yes
  label: "Time in 2-8C Temp Range: Shipments"

  dimension: prim_key {
    type: string
    hidden: yes
    primary_key: yes
    sql: concat(${country_grant}, ${temp_range}, ${shipment_id}, ${date_date}) ;;
  }

  dimension: id {
    label: "Company ID"
    hidden: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: country_grant {
    type: string
    sql: ${TABLE}.country_grant ;;
  }

  dimension_group: date {
    type: time
    label: "Temp Date"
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
    sql: ${TABLE}.recorded_at ;;
  }

  dimension: days_in_range_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.days_in_range ;;
  }

  measure: days_in_range {
    type: sum_distinct
    sql_distinct_key: ${prim_key};;
    sql: ${days_in_range_dim} ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: hours_in_range_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.hours_in_range ;;
  }

  measure: hours_in_range  {
    type: sum_distinct
    sql_distinct_key: ${prim_key} ;;
    sql: ${hours_in_range_dim} ;;
  }

  dimension: mins_in_range_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.mins_in_range ;;
  }

  measure: mins_in_range {
    type: sum_distinct
    sql_distinct_key: ${prim_key} ;;
    sql: ${mins_in_range_dim} ;;
  }

  dimension: name {
    label: "Company Name"
    hidden: yes
    type: string
    sql: ${TABLE}.name ;;
  }

  dimension: shipment_id {
    type: string
    sql: ${TABLE}.shipment_id ;;
  }

  dimension: temp_range {
    type: string
    sql: ${TABLE}.temp_range ;;
  }

  dimension: weeks_in_range {
    type: number
    sql: ${TABLE}.weeks_in_range ;;
  }

  measure: count {
    type: count
    drill_fields: [id, name]
  }
}
