view: shipment_has_excursion {
  sql_table_name: `parsyl`.`prod_silver`.shipment_has_excursion ;;
  suggestions: yes

  dimension: has_excursion {
    type: number
    sql: ${TABLE}.has_excursion ;;
  }

  dimension: shipment_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.shipment_id ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
