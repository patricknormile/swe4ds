view: product_profile {
  sql_table_name: `parsyl`.`prod_silver`.product_profile ;;
  drill_fields: [id]
  suggestions: yes

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: company_id {
    hidden: yes
    type: string
    sql: ${TABLE}.company_id ;;
  }

  dimension: created_at {
    hidden: yes
    type: string
    sql: ${TABLE}.created_at ;;
  }

  dimension: global {
    type: yesno
    sql: ${TABLE}.global ;;
  }

  dimension: group_id {
    hidden: yes
    type: string
    sql: ${TABLE}.group_id ;;
  }

  dimension: name {
    type: string
    sql: ${TABLE}.name ;;
  }

  dimension: profile {
    type: string
    sql: ${TABLE}.profile ;;
  }

  dimension: profile_id {
    type: string
    sql: ${TABLE}.profile_id ;;
  }

  dimension: scan_ux {
    type: string
    sql: ${TABLE}.scan_ux ;;
  }

  dimension_group: updated_at {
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
    sql: ${TABLE}.updated_at;;
  }

  dimension: version {
    type: number
    sql: ${TABLE}.version ;;
  }

  measure: count {
    type: count
    drill_fields: [id, name]
  }
}
