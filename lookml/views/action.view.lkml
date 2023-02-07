view: action {
  sql_table_name: `parsyl`.`prod_silver`.action_cause_resolution ;;
  drill_fields: [id]
  suggestions: no


  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: action_cause_id {
    hidden: yes
    type: string
    sql: ${TABLE}.action_cause_id ;;
  }

  dimension: action_resolution_id {
    hidden: yes
    type: string
    sql: ${TABLE}.action_resolution_id ;;
  }

  dimension: cause_description {
    label: "Cause"
    type: string
    sql: ${TABLE}.cause_description ;;
  }

  dimension: company_id {
    hidden: yes
    type: string
    sql: ${TABLE}.company_id ;;
  }

  dimension: container_id {
    type: string
    sql: ${TABLE}.container_id ;;
  }

  dimension: resolution_description {
    label: "Resolution"
    type: string
    sql: ${TABLE}.resolution_description ;;
  }

  dimension: cause_resolution_pair {
    label: "Cause-Resolution Pair"
    type: string
    sql: concat(${TABLE}.cause_description, "-->", ${TABLE}.resolution_description) ;;
  }

  dimension_group: updated {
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

  dimension: user_id {
    type: string
    hidden: yes
    sql: ${TABLE}.user_id ;;
  }

  measure: count {
    type: count
    drill_fields: [id, user.id, user.name, user.first_name, user.last_name]
  }
}
