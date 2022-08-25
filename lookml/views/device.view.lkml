view: device {
  sql_table_name: dbt_flierheimer_silver.device ;;
  drill_fields: [id]
  suggestions: no
  label: "Devices"

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  # TODO
  dimension: active {
    hidden: yes
    type: string
    sql: ${TABLE}.active ;;
  }

  dimension_group: associated {
    type: time
    convert_tz: no
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.associated_at ;;
  }

  dimension: batch_id {
    type: string
    sql: ${TABLE}.batch_id ;;
  }

  dimension: company_id {
    hidden: yes
    type: string
    sql: ${TABLE}.company_id ;;
  }

  dimension_group: created {
    hidden: yes
    type: time
    convert_tz: no
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.created_at ;;
  }

  dimension: device_id_long {
    hidden: yes
    type: string
    sql: ${TABLE}.device_id_long ;;
  }

  dimension: device_id_med {
    hidden: yes
    type: string
    sql: ${TABLE}.device_id_med ;;
  }

  dimension: device_id_short {
    hidden: yes
    type: string
    sql: ${TABLE}.device_id_short ;;
  }

  dimension: label {
    type: string
    sql: ${TABLE}.label ;;
  }

  dimension: lifecycle {
    type: string
    sql: ${TABLE}.lifecycle ;;
  }

  dimension: notes {
    type: string
    sql: ${TABLE}.notes ;;
  }

  dimension_group: updated {
    hidden: yes
    type: time
    convert_tz: no
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.updated_at ;;
  }

  measure: count {
    type: count
    drill_fields: [id]
  }
}
