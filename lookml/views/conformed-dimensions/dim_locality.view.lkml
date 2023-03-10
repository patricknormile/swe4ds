view: dim_locality {
  sql_table_name: conformed_dimensions.dim_locality ;;
  label: "Locality"
  suggestions: yes

  dimension: locality_key {
    primary_key: yes
    hidden: yes
    type: number
    sql: ${TABLE}.locality_key ;;
  }

  dimension: city_name {
    type: string
    sql: ${TABLE}.city_name ;;
  }

  dimension: country_name {
    type: string
    sql: ${TABLE}.country_name ;;
  }

  dimension: locality_type {
    type: string
    sql: ${TABLE}.locality_type ;;
  }

  dimension: neighborhood_name {
    type: string
    sql: ${TABLE}.neighborhood_name ;;
  }

  dimension: region_name {
    type: string
    sql: ${TABLE}.region_name ;;
  }

  dimension: subdivision_name {
    type: string
    sql: ${TABLE}.subdivision_name ;;
  }

  measure: count {
    type: count
    drill_fields: [country_name, region_name, subdivision_name, city_name, neighborhood_name]
  }
}
