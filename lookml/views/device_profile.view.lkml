view: device_profile {
  sql_table_name: `parsyl`.`prod_silver`.device_profile_container ;;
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

  dimension: company_name {
    type: string
    sql: ${TABLE}.company_name ;;
  }

  dimension: company_market {
    type: string
    sql: ${TABLE}.company_market ;;
  }

  # Deprecated
  dimension: name {
    type: string
    sql: ${TABLE}.company_name ;;
  }

  dimension: market {
    type: string
    sql: ${TABLE}.company_market ;;
  }

  dimension: industry {
    type: string
    hidden: yes
    sql: ${TABLE}.company_market ;;
  }
}
