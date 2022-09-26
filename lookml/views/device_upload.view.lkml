view: device_upload {
  sql_table_name: dbt_flierheimer_silver.device_upload ;;
  suggestions: yes

  dimension: client_id {
    hidden: yes
    type: string
    sql: ${TABLE}.client_id ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: gateway_id {
    type: string
    sql: ${TABLE}.gateway_id ;;
  }

  dimension_group: latest_sensor_data {
    hidden: yes
    convert_tz: no
    type: time
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.latest_sensor_data ;;
  }

  dimension: location_id {
    hidden: yes
    type: string
    sql: ${TABLE}.location_id ;;
  }

  dimension_group: uploaded {
    hidden: no
    convert_tz: no
    type: time
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.uploaded_at ;;
  }

  dimension: user_agent {
    hidden: yes
    type: string
    sql: ${TABLE}.user_agent ;;
  }

  dimension: user_id {
    type: string
    sql: ${TABLE}.user_id ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }

  dimension: gateway_model {
    type: string
    sql: ${TABLE}.gateway_model ;;
  }
}
