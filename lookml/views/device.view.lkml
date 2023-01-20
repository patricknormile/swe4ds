view: device {
  sql_table_name: `parsyl`.`prod_silver`.device ;;
  drill_fields: [id]
  suggestions: yes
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

  dimension: place_id {
    type: string
    sql: ${TABLE}.place_id ;;
  }

  # Deprecated
  dimension: group_id {
    type: string
    sql: ${TABLE}.place_id ;;
  }

  dimension: description {
    type: string
    sql: ${TABLE}.description ;;
  }

  dimension: manufacturer {
    type: string
    sql: ${TABLE}.manufacturer ;;
  }

  dimension: version {
    type: number
    sql: ${TABLE}.version ;;
  }

  dimension: model {
    type: string
    sql: ${TABLE}.model ;;
  }

  dimension: make {
    type: string
    sql: ${TABLE}.make ;;
  }

  dimension: type {
    type: string
    sql: ${TABLE}.type ;;
  }

  dimension: battery_used {
    label: "Battery Usage (mAh)"
    type: number
    sql: ${TABLE}.battery_used ;;
  }

  dimension: battery_approx_pct_used {
    label: "Battery Usage (%)"
    type: number
    sql: ${TABLE}.battery_approx_pct_used ;;
  }

  measure: count {
    type: count
    drill_fields: [id]
  }
}
