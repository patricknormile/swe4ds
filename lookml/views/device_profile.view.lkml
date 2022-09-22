view: device_profile {
  sql_table_name: prod_silver.device_profile ;;
  drill_fields: [id]
  suggestions: yes

  dimension: id {
    hidden: yes
    primary_key: yes
    type: number
    sql: ${TABLE}.id ;;
  }

  dimension: container_id {
    type: string
    sql: ${TABLE}.container_id ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: profile_id {
    type: string
    sql: ${TABLE}.profile_id ;;
  }

  dimension: profile_type {
    type: string
    sql: ${TABLE}.profile_type ;;
  }

  dimension: name {
    label: "Company Name"
    type: string
    sql: ${TABLE}.name ;;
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
}
