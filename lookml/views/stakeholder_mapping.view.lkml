view: stakeholder_mapping {
  sql_table_name: `parsyl`.`prod_silver`.stakeholder_mapping ;;
  drill_fields: [id]
  suggestions: yes

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: company_id {
    type: string
    sql: ${TABLE}.company_id ;;
  }

  dimension: company_name {
    type: string
    sql: ${TABLE}.company_name ;;
  }

  dimension: relationship_type {
    type: string
    sql: ${TABLE}.relationship_type ;;
  }

  dimension: shipment_id {
    type: string
    sql: ${TABLE}.shipment_id ;;
  }

  measure: count {
    type: count
    drill_fields: [id, company_name]
  }
}
