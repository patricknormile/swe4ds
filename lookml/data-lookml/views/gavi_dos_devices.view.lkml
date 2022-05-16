view: gavi_dos_devices {
  sql_table_name: prod_bronze.gavi_dos_devices ;;
  suggestions: yes

  dimension: country_grant {
    type: string
    sql: ${TABLE}.country_grant ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
