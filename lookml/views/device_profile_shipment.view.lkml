view: device_profile_shipment {
  sql_table_name: `parsyl`.`prod_silver`.device_profile_shipment ;;
  drill_fields: [id]
  suggestions: yes

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: device_id {
    type: string
    sql: ${TABLE}.device_id ;;
  }

  dimension: company_market {
    type: string
    sql: ${TABLE}.company_market ;;
  }

  dimension: company_name {
    type: string
    sql: ${TABLE}.company_name ;;
  }

  dimension: profile_id {
    type: string
    sql: ${TABLE}.profile_id ;;
  }

  dimension: profile_type {
    type: string
    sql: ${TABLE}.profile_type ;;
  }

  dimension: shipment_id {
    type: string
    sql: ${TABLE}.shipment_id ;;
  }

  measure: count {
    type: count
    drill_fields: [id, name]
  }

  # Deprecated

  dimension: market {
    type: string
    hidden: yes
    sql: ${TABLE}.company_market ;;
  }

  dimension: name {
    type: string
    hidden: yes
    sql: ${TABLE}.company_name ;;
  }
}
