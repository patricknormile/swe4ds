view: lineage_inventory_qa {
  sql_table_name: parsyl_dev.dbt_amcdougal.lineage_inventory_agg ;;
  suggestions: yes

  dimension: avg_temperature {
    type: number
    sql: ${TABLE}.avg_temperature ;;
  }

  dimension: customer_id {
    type: number
    sql: ${TABLE}.customer_id ;;
  }
  dimension: customer_name {
    type: string
    sql:${TABLE}.customer_name ;;
  }

  dimension: parent_customer_id {
    type: number
    sql: ${TABLE}.ulitmate_parent_customer_enterprise_id ;;
  }

  dimension: parent_customer_name {
    type: string
    sql:${TABLE}.warehouse_customer_name ;;
  }

  dimension: destination_address_line1 {
    type: string
    sql: ${TABLE}.destination_address_line1 ;;
  }

  dimension: destination_city {
    type: string
    sql: ${TABLE}.destination_city ;;
  }

  dimension: destination_location_code {
    type: string
    map_layer_name: us_zipcode_tabulation_areas
    sql: ${TABLE}.destination_location_code ;;
  }

  dimension: destination_location_name {
    type: string
    sql: ${TABLE}.destination_location_name ;;
  }

  dimension: destination_state {
    type: string
    sql: ${TABLE}.destination_state ;;
  }

  dimension: dwell_time_dim {
    type: number
    sql: ${TABLE}.dwell_time ;;
  }

  dimension: weighted_dwell_time {
    hidden: yes
    type: number
    sql: ${dwell_time_dim}*${quantity} ;;
  }

  dimension: weighted_average_dwell_time_dim {
    hidden: yes
    type: number
    sql: sum(${weighted_dwell_time})/sum(${quantity}) ;;
  }

  measure: weighted_average_dwell_time {
    type: number
    sql: round(${weighted_average_dwell_time_dim},2) ;;
  }

  dimension: facility_id {
    type: number
    sql: ${TABLE}.facility_id ;;
  }

  dimension: facility_name {
    type: string
    sql: ${TABLE}.facility_name ;;
  }

  dimension: inbound_purchase_order_number {
    type: string
    sql: ${TABLE}.inbound_purchase_order_number ;;
  }

  dimension: inbound_order_detail_id {
    type: string
    sql: ${TABLE}.inbound_order_detail_id ;;
  }

  dimension: item_id {
    type: string
    sql: ${TABLE}.item_id ;;
  }

  dimension: origin_address_line1 {
    type: string
    sql: ${TABLE}.origin_address_line1 ;;
  }

  dimension: origin_city {
    type: string
    sql: ${TABLE}.origin_city ;;
  }

  dimension: origin_location_code {
    type: string
    sql: ${TABLE}.origin_location_code ;;
  }

  dimension: origin_location_name {
    type: string
    sql: ${TABLE}.origin_location_name ;;
  }

  dimension: origin_state {
    type: string
    sql: ${TABLE}.origin_state ;;
  }

  dimension: outbound_sales_order_number {
    type: string
    sql: ${TABLE}.outbound_sales_order_number ;;
  }

  dimension: outbound_order_detail_id {
    type: string
    sql: ${TABLE}.outbound_order_detail_id ;;
  }

  dimension: product_code {
    type: string
    sql: ${TABLE}.product_code ;;
  }

  dimension: product_description {
    type: string
    sql: ${TABLE}.product_description ;;
  }

  dimension: item_category_description {
    type: string
    sql: ${TABLE}.item_category_description ;;
  }

  dimension: quantity {
    type: number
    sql: ${TABLE}.quantity ;;
  }

  dimension_group: received_datetime {
    type: time
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.received_datetime ;;
  }

  dimension: id {
    type: number
    primary_key: yes
    sql: ${TABLE}.id ;;
  }

  dimension: dumped {
    type: yesno
    sql: ${TABLE}.dumped ;;
  }

  dimension: returned {
    type: yesno
    sql: ${TABLE}.returned ;;
  }

  dimension: commodity {
    type: string
    sql: ${TABLE}.commodity ;;
  }

  dimension: min_recommended_temp {
    type: number
    sql: ${TABLE}.min_recommended_temp ;;
  }

  dimension: max_recommended_temp {
    type: number
    sql: ${TABLE}.max_recommended_temp  ;;
  }

  dimension: excursion_flag {
    type: yesno
    sql: ${TABLE}.excursion_flag ;;
  }

  dimension_group: shipped_datetime {
    type: time
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.shipped_datetime ;;
  }

  dimension: temp_category {
    type: string
    sql: ${TABLE}.temp_category ;;
  }

  measure: count {
    type: count
    drill_fields: [facility_name, parent_customer_name, customer_name]
  }
}
