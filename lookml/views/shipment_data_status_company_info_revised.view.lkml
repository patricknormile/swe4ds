view: shipment_data_status_company_info_revised {
  sql_table_name: dbt_flierheimer_gold.shipment_data_status_company_info_revised ;;
  suggestions: no

  dimension: company_id {
    type: string
    sql: ${TABLE}.company_id ;;
  }

  dimension: company_name {
    type: string
    sql: ${TABLE}.company_name ;;
  }

  dimension: no_data_devices_count_dim {
    type: number
    sql: ${TABLE}.no_data_devices_count ;;
  }

  measure: no_data_devices_count {
    type: sum_distinct
    sql_distinct_key: ${shipment_id} ;;
    sql: ${no_data_devices_count_dim} ;;
  }

  dimension: shipment_devices_count_dim {
    type: number
    sql: ${TABLE}.shipment_devices_count ;;
  }

  measure: shipment_devices_count {
    type: sum_distinct
    sql_distinct_key: ${shipment_id} ;;
    sql: ${shipment_devices_count_dim} ;;
  }

  dimension: shipment_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.shipment_id ;;
  }

  measure: count {
    type: count
    drill_fields: [company_name]
  }
}
