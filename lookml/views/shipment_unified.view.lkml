view: shipment_unified {
  sql_table_name: `parsyl`.`prod_silver`.shipment_unified ;;
  drill_fields: [id]
  suggestions: yes

  dimension: parsyl_id {
    label: "Parsyl Shipment ID"
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: advanced_ship_notice {
    type: string
    sql: ${TABLE}.advanced_ship_notice ;;
  }

  dimension: air_waybill {
    type: string
    sql: ${TABLE}.air_waybill ;;
  }

  dimension: arrival_month {
    type: number
    hidden: yes
    sql: ${TABLE}.arrival_month ;;
  }

  dimension: arrival_year {
    type: number
    hidden: yes
    sql: ${TABLE}.arrival_year ;;
  }

  dimension: market {
    type: string
    sql: ${TABLE}.market ;;
  }

  dimension_group: end_date {
    label: "Arrival"
    type: time
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year,
      time_of_day
    ]
    sql: ${TABLE}.arrived_at ;;
  }

  dimension: auto_destination {
    label: "Destination Set Automatically"
    type: yesno
    sql: ${TABLE}.auto_destination ;;
  }

  dimension: auto_generated {
    label: "Shipment Generated Automatically"
    type: yesno
    sql: ${TABLE}.auto_generated ;;
  }

  dimension: auto_origin {
    label: "Origin Set Automatically"
    type: yesno
    sql: ${TABLE}.auto_origin ;;
  }

  dimension: bill_of_lading {
    type: string
    sql: ${TABLE}.bill_of_lading ;;
  }

  dimension: cdt_end_tod {
    type: string
    label: "Central Daylight Time Shipment Ending Time of Day"
    sql: ${TABLE}.cdt_end_tod ;;
  }

  dimension: cdt_start_hour {
    type: number
    label: "Central Daylight Time Shipment Departure Hour"
    sql: ${TABLE}.cdt_start_hour ;;
  }

  dimension: cdt_start_tod {
    type: string
    sql: ${TABLE}.cdt_start_tod ;;
  }

  dimension: cdt_stop_hour {
    type: number
    label: "Central Daylight Time Shipment Arrival Hour"
    sql: ${TABLE}.cdt_stop_hour ;;
  }

  dimension: company_id {
    type: string
    hidden: yes
    sql: ${TABLE}.company_id ;;
  }

  dimension: company_name {
    type: string
    sql: ${TABLE}.company_name ;;
  }

  dimension: container_number {
    type: string
    sql: ${TABLE}.container_number ;;
  }

  dimension: conveyance_1 {
    type: string
    label: "First Conveyance"
    sql: case when ${TABLE}.conveyance_1 like "%boat%" then "ocean marine" when ${TABLE}.conveyance_1 like "%ship%" then "ocean marine" else  ${TABLE}.conveyance_1 end  ;;
  }

  dimension: collapsed_conveyances {
    label: "Collapsed Conveyance"
    sql: case when ${conveyance_1} like "%ocean marine%" then "ocean marine" else ${conveyance_1} end ;;
  }

  dimension: conveyance_model {
    type: string
    sql: ${TABLE}.conveyance_model ;;
  }

  dimension_group: created {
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
    sql: ${TABLE}.created_at ;;
  }

  dimension: data_source {
    type: string
    sql: ${TABLE}.data_source ;;
  }

  dimension_group: start_date {
    type: time
    label: "Departure"
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year,
      time_of_day
    ]
    sql: ${TABLE}.departed_at ;;
  }

  dimension_group: shipment_duration {
    type: duration
    sql_start: ${start_date_raw} ;;
    sql_end: ${end_date_raw} ;;
    intervals: [day, hour, week, minute]
  }


  dimension: departure_month {
    type: number
    hidden: yes
    sql: ${TABLE}.departure_month ;;
  }

  dimension: departure_year {
    type: number
    hidden: yes
    sql: ${TABLE}.departure_year ;;
  }

  dimension: description {
    type: string
    sql: ${TABLE}.description ;;
  }

  dimension: destination {
    type: string
    sql: ${TABLE}.destination ;;
  }

  dimension: route {
    type: string
    sql: concat(${origin}, " to ", ${destination}) ;;
  }

  dimension: route_country {
    type: string
    sql: concat(${origin_country}, " to ", ${destination_country}) ;;
  }

  dimension: destination_country {
    type: string
    map_layer_name: countries
    sql: ${TABLE}.destination_country ;;
  }

  dimension: destination_country_code {
    type: string
    map_layer_name: countries
    sql: ${TABLE}.destination_country_code ;;
  }

  dimension: destination_county {
    type: string
    sql: ${TABLE}.destination_county ;;
  }

  dimension: destination_house_no {
    type: string
    sql: ${TABLE}.destination_house_no ;;
  }

  dimension: destination_id {
    type: string
    hidden: yes
    sql: ${TABLE}.destination_id ;;
  }

  dimension: destination_lat {
    type: number
    hidden: yes
    sql: ${TABLE}.destination_lat ;;
  }

  dimension: destination_locality {
    type: string
    sql: ${TABLE}.destination_locality ;;
  }

  dimension: destination_long {
    type: number
    hidden: yes
    sql: ${TABLE}.destination_lon ;;
  }

  dimension: destination_lat_long {
    label: "Destination Lat/Long"
    type: location
    sql_latitude: ${TABLE}.destination_lat;;
    sql_longitude: ${TABLE}.destination_lon ;;
  }

  dimension: destination_neighborhood {
    type: string
    sql: ${TABLE}.destination_neighborhood ;;
  }

  dimension: destination_postal_code {
    type: zipcode
    sql: ${TABLE}.destination_postal_code ;;
  }

  dimension: destination_street {
    type: string
    sql: ${TABLE}.destination_street ;;
  }

  dimension: destination_street_address {
    type: string
    sql: ${TABLE}.destination_street_address ;;
  }

  dimension: destination_region_code {
    type: string
    sql: ${TABLE}.destination_region_code ;;
  }

  dimension: destination_region_full {
    type: string
    sql: ${TABLE}.destination_region_full ;;
  }

  dimension: destination_town {
    type: string
    sql: ${TABLE}.destination_town ;;
  }

  dimension: shelf_life_lost {
    type: number
    sql: ${TABLE}.shelf_life_lost ;;
  }

  dimension: destination_type {
    type: string
    sql: ${TABLE}.destination_type ;;
  }

  dimension: goods {
    type: string
    sql: ${TABLE}.goods ;;
  }

  dimension: goods_category {
    type: string
    hidden: yes
    sql: ${TABLE}.goods_category ;;
  }

  dimension: goods_category_cleaned {
    type: string
    label: "Goods Category"
    sql: ${TABLE}.goods_category_cleaned ;;
  }

  dimension: goods_category_collapsed {
    label: "Collapsed Goods Categories"
    type: string
    sql: case when ${goods_category_cleaned} like "%Seafood%" then "Seafood" else ${goods_category_cleaned} end ;;
  }

  dimension: had_claim {
    type: yesno
    label: "Shipment Had Claim"
    sql: ${TABLE}.had_claim ;;
  }

  dimension: had_excursion {
    type: yesno
    label: "Shipment Had Excursion"
    sql: ${TABLE}.had_excursion ;;
  }

  dimension: has_commodity {
    type: yesno
    label: "Shipment Has Commodity"
    sql: ${TABLE}.has_commodity ;;
  }

  dimension: has_data {
    type: yesno
    label: "Shipment Has Parsyl Web App Data"
    sql: ${TABLE}.has_data ;;
  }

  dimension: has_stopped {
    type: yesno
    label: "Shipment Has Stopped"
    sql: ${TABLE}.has_stopped ;;
  }

  dimension: insured_value_id {
    type: string
    sql: ${TABLE}.insured_value_id ;;
  }

  dimension: name {
    type: string
    sql: ${TABLE}.name ;;
  }

  dimension: origin {
    type: string
    sql: ${TABLE}.origin ;;
  }

  dimension: origin_country {
    type: string
    map_layer_name: countries
    sql: ${TABLE}.origin_country ;;
  }

  dimension: origin_country_code {
    type: string
    map_layer_name: countries
    sql: ${TABLE}.origin_country_code ;;
  }

  dimension: origin_county {
    type: string
    sql: ${TABLE}.origin_county ;;
  }

  dimension: origin_house_no {
    type: string
    sql: ${TABLE}.origin_house_no ;;
  }

  dimension: origin_id {
    type: string
    hidden: yes
    sql: ${TABLE}.origin_id ;;
  }

  dimension: origin_lat {
    type: number
    hidden: yes
    sql: ${TABLE}.origin_lat ;;
  }

  dimension: origin_locality {
    type: string
    sql: ${TABLE}.origin_locality ;;
  }

  dimension: origin_lon {
    type: number
    hidden: yes
    sql: ${TABLE}.origin_lon ;;
  }

  dimension: origin_lat_long {
    label: "Origin Lat/Long"
    type: location
    sql_latitude: ${TABLE}.origin_lat;;
    sql_longitude: ${TABLE}.origin_lon ;;
  }


  dimension: origin_neighborhood {
    type: string
    sql: ${TABLE}.origin_neighborhood ;;
  }

  dimension: origin_postal_code {
    type: zipcode
    sql: ${TABLE}.origin_postal_code ;;
  }

  dimension: origin_street {
    type: string
    sql: ${TABLE}.origin_street ;;
  }

  dimension: origin_street_address {
    type: string
    sql: ${TABLE}.origin_street_address ;;
  }

  dimension: origin_region_code {
    type: string
    sql: ${TABLE}.origin_region_code ;;
  }

  dimension: origin_region_full {
    type: string
    sql: ${TABLE}.origin_region_full ;;
  }

  dimension: origin_town {
    type: string
    sql: ${TABLE}.origin_town ;;
  }

  dimension: origin_type {
    type: string
    sql: ${TABLE}.origin_type ;;
  }

  dimension: purchase_order {
    type: string
    sql: ${TABLE}.purchase_order ;;
  }

  dimension: id {
    type: string
    label: "Shipment ID"
    primary_key: yes
    sql: ${TABLE}.row_id ;;
  }

  dimension: start {
    type: number
    hidden: yes
    sql: ${TABLE}.`start` ;;
  }

  dimension: start_hour_utc {
    type: number
    hidden: yes
    sql: ${TABLE}.start_hour_utc ;;
  }

  dimension: stop {
    type: number
    hidden: yes
    sql: ${TABLE}.stop ;;
  }

  dimension: stop_hour_utc {
    type: number
    hidden: yes
    sql: ${TABLE}.stop_hour_utc ;;
  }

  dimension: stopped_by_gateway {
    type: yesno
    label: "Shipment was Stopped by Gateway"
    sql: ${TABLE}.stopped_by_gateway ;;
  }

  dimension_group: updated {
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
    sql: ${TABLE}.updated_at ;;
  }

  dimension: world_region {
    type: string
    sql: ${TABLE}.world_region ;;
  }

  measure: count {
    type: count
    hidden: yes
    drill_fields: [id, company_name, name]
  }
}
