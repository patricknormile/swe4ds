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

  dimension: no_data_devices_count {
    type: number
    sql: ${TABLE}.no_data_devices_count ;;
  }

  dimension: shipment_devices_count {
    type: number
    sql: ${TABLE}.shipment_devices_count ;;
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
