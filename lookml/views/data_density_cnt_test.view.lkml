view: data_density_cnt_test {
  sql_table_name: dbt_flierheimer_gold.data_density_cnt_test ;;
  suggestions: yes

  dimension: container_id {
    type: string
    primary_key: yes
    sql: ${TABLE}.container_id ;;
  }

  dimension: has_data {
    type: yesno
    sql: ${TABLE}.has_data ;;
  }

  dimension: has_location {
    type: yesno
    sql: ${TABLE}.has_location ;;
  }

  dimension: has_make {
    type: yesno
    sql: ${TABLE}.has_make ;;
  }

  dimension: has_model {
    type: yesno
    sql: ${TABLE}.has_model ;;
  }

  dimension: has_profile {
    type: yesno
    sql: ${TABLE}.has_profile ;;
  }

  measure: count {
    type: count
    drill_fields: []
  }
}
