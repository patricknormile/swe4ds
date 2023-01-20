view: container_data_status {
  sql_table_name: `parsyl`.`prod_silver`.container_data_status ;;
  suggestions: no
  label: "Container Data Status"

  dimension: cnt_devs_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.cnt_devs ;;
  }

  measure: cnt_devs {
    label: "Total Associated Devices"
    type: sum_distinct
    sql_distinct_key: ${container_id} ;;
    sql: ${cnt_devs_dim} ;;
  }

  dimension: container_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.container_id ;;
  }

  dimension: offloaded_devices_dim {
    type: number
    hidden: yes
    sql: ${TABLE}.offloaded_devices ;;
  }

  measure: offloaded_devices {
    label: "Total Devices Offloading"
    type: sum_distinct
    sql_distinct_key: ${container_id} ;;
    sql: ${offloaded_devices_dim} ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
