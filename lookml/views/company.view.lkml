view: company {
  sql_table_name: `parsyl`.`prod_silver`.company ;;
  drill_fields: [id]
  suggestions: yes
  label: "Companies"

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: can_download_csv {
    type: yesno
    sql: ${TABLE}.can_download_csv ;;
  }

  dimension_group: created {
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

  dimension: description {
    type: string
    sql: ${TABLE}.description ;;
  }

  dimension: is_insured {
    type: yesno
    sql: ${TABLE}.is_insured ;;
  }

  # Deprecated
  dimension: industry {
    type: string
    hidden: yes
    sql: ${TABLE}.market ;;
  }

  dimension: market {
    type: string
    sql: ${TABLE}.market ;;
  }

  dimension: name {
    type: string
    sql: ${TABLE}.name ;;
  }

  dimension: shipping_experience {
    type: string
    sql: ${TABLE}.shipping_experience ;;
  }

  dimension: updated_at {
    hidden: yes
    type: string
    sql: ${TABLE}.updated_at ;;
  }

  measure: count {
    type: count
    drill_fields: [id, name]
  }
}
