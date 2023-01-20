# TODO: Update the name of this view to `container_place`.
view: container_place {
  sql_table_name: `parsyl`.`prod_silver`.container_place ;;
  suggestions: yes
  label: "Container Groupings"

  dimension: company_id {
    type: string
    sql: ${TABLE}.company_id ;;
  }

  dimension: container_description {
    type: string
    sql: ${TABLE}.container_description ;;
  }

  dimension: container_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.container_id ;;
  }

  dimension: location_id {
    type: string
    sql: ${TABLE}.location_id ;;
  }

  dimension: container_name {
    type: string
    sql: ${TABLE}.container_name ;;
  }

  dimension: container_type {
    type: string
    sql: ${TABLE}.container_type ;;
  }

  dimension: place1_description {
    type: string
    sql: ${TABLE}.place1_description ;;
  }

  dimension: place1_id {
    type: string
    sql: ${TABLE}.place1_id ;;
  }

  dimension: place1_name {
    type: string
    sql: ${TABLE}.place1_name ;;
  }

  dimension: place1_type {
    type: string
    sql: ${TABLE}.place1_type ;;
  }

  dimension: place2_description {
    type: string
    sql: ${TABLE}.place2_description ;;
  }

  dimension: place2_id {
    type: string
    sql: ${TABLE}.place2_id ;;
  }

  dimension: place2_name {
    type: string
    sql: ${TABLE}.place2_name ;;
  }

  dimension: place2_type {
    type: string
    sql: ${TABLE}.place2_type ;;
  }

  dimension: place3_description {
    type: string
    sql: ${TABLE}.place3_description ;;
  }

  dimension: place3_id {
    type: string
    sql: ${TABLE}.place3_id ;;
  }

  dimension: place3_name {
    type: string
    sql: ${TABLE}.place3_name ;;
  }

  dimension: place3_type {
    type: string
    sql: ${TABLE}.place3_type ;;
  }

  measure: count {
    type: count
    drill_fields: [container_name, place1_name, place2_name, place3_name]
  }
}
