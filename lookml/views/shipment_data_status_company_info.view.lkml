view: shipment_data_status_company_info {
  drill_fields: [id]
  suggestions: yes

  derived_table: {
    sql:
    select
      *,
      case when offloaded_devices >= 1 then 1 else 0 end offload_bool
      from prod_gold.shipment_data_status_company_info;;

  }

  dimension: id {
    hidden: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: company_name {
    type: string
    label: "Company Name"
    sql: ${TABLE}.company_name ;;
  }

  dimension: offloaded_devices_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.offloaded_devices ;;
  }

  measure: offloaded_devices {
    label: "Total Offloaded Devices"
    type: sum_distinct
    sql_distinct_key: ${shipment_id} ;;
    sql: ${offloaded_devices_dim} ;;
  }

  dimension: offload_bool {
    label: "Offload Boolean"
    type: number
    sql: ${TABLE}.offload_bool ;;
  }

  dimension: ship_devs_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.ship_devs ;;
  }

  measure: ship_devs {
    label: "Total Shipment Devices"
    type: sum_distinct
    sql_distinct_key: ${shipment_id} ;;
    sql: ${ship_devs_dim} ;;
  }

  dimension_group: ship_end {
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
    sql: ${TABLE}.ship_end_date ;;
  }

  dimension_group: ship_start {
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
    sql: ${TABLE}.ship_start_date ;;
  }

  dimension: shipment_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.shipment_id ;;
  }

  measure: count {
    type: count
    drill_fields: [id, company_name]
  }
}
