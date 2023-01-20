view: shipment {
  sql_table_name: `parsyl`.`prod_silver`.shipment ;;
  drill_fields: [id]
  suggestions: yes
  label: "Shipments"

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: arrival_month {
    hidden: yes
    type: number
    sql: ${TABLE}.arrival_month ;;
  }

  dimension: arrival_month_name {
    hidden: yes
    type: string
    sql: ${TABLE}.arrival_month_name ;;
  }

  dimension: arrival_year {
    hidden: yes
    type: number
    sql: ${TABLE}.arrival_year ;;
  }

  # TODO: Enable once we have converted to a boolean column
  dimension: auto_generated {
    hidden: no
    type: string
    sql: ${TABLE}.auto_generated ;;
  }

  dimension: cdt_start_tod {
    type: string
    sql: ${TABLE}.cdt_start_tod ;;
  }

  dimension: cdt_end_tod_dim {
    hidden: yes
    type: string
    sql: ${TABLE}.cdt_end_tod ;;
  }

  dimension: cdt_arrival_hour {
    type: number
    sql: ${TABLE}.cdt_stop_hour ;;
  }

  dimension: cdt_end_tod {
    label: "Central Daylight Time Shipment Ending Time of Day"
    type: string
    sql: case when ${cdt_end_tod_dim} = "morning" then "before noon" when ${cdt_end_tod_dim} = "afternoon" then "after noon" when ${cdt_end_tod_dim} = "evening" then "after noon" else "error" end ;;
  }

  dimension: company_id {
    hidden: yes
    type: string
    sql: ${TABLE}.company_id ;;
  }

  dimension_group: created {
    type: time
    convert_tz: no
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

  dimension: departure_month {
    hidden: yes
    type: number
    sql: ${TABLE}.departure_month ;;
  }

  dimension: departure_month_name {
    hidden: yes
    type: string
    sql: ${TABLE}.departure_month_name ;;
  }

  dimension: departure_year {
    hidden: yes
    type: number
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

  dimension: destination_lat_long {
    label: "Destination Lat/Long"
    type: location
    sql_latitude: ${TABLE}.destination_lat;;
    sql_longitude: ${TABLE}.destination_long ;;
  }

  dimension: route {
    type: string
    sql: concat(${origin}, " to ", ${destination}) ;;
  }

  dimension: destination_id {
    hidden: yes
    type: string
    sql: ${TABLE}.destination_id ;;
  }

  dimension: destination_street_address {
    map_layer_name: us_counties_fips
    type: string
    sql: ${TABLE}.destination_street_address ;;
  }

  dimension: destination_locality {
    map_layer_name: us_counties_fips
    type: string
    sql: ${TABLE}.destination_locality ;;
  }

  dimension: destination_region {
    map_layer_name: us_states
    type: string
    sql: ${TABLE}.destination_region ;;
  }

  dimension: destination_postal_code {
    map_layer_name: us_zipcode_tabulation_areas
    type: string
    sql: ${TABLE}.destination_postal_code ;;
  }

  dimension: destination_country_abbrev {
    map_layer_name: countries
    type: string
    sql: ${TABLE}.destination_country_abbrev ;;
  }

  dimension_group: end_date {
    label: "Arrival"
    type: time
    convert_tz: no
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

  dimension: goods {
    type: string
    sql: ${TABLE}.goods ;;
  }

  dimension: goods_category_cleaned {
    label: "Goods Category"
    type: string
    sql: ${TABLE}.goods_category_cleaned ;;
  }

  dimension: goods_category_collapsed {
    label: "Collapsed Goods Categories"
    type: string
    sql: case when ${goods_category_cleaned} like "%Seafood%" then "Seafood" else ${goods_category_cleaned} end ;;
  }

  dimension: identifiers {
    type: string
    sql: ${TABLE}.identifiers ;;
  }

  dimension: insured_value_id {
    hidden: no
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

  dimension: origin_lat_long {
    label: "Origin Lat/Long"
    type: location
    sql_latitude: ${TABLE}.origin_lat;;
    sql_longitude: ${TABLE}.origin_lon ;;
  }

  dimension: origin_id {
    hidden: yes
    type: string
    sql: ${TABLE}.origin_id ;;
  }

  dimension: origin_street_address {
    map_layer_name: us_counties_fips
    type: string
    sql: ${TABLE}.origin_street_address ;;
  }

  dimension: origin_locality {
    map_layer_name: us_counties_fips
    type: string
    sql: ${TABLE}.origin_locality ;;
  }

  dimension: origin_region {
    map_layer_name: us_states
    type: string
    sql: ${TABLE}.origin_region ;;
  }

  dimension: origin_postal_code {
    map_layer_name: us_zipcode_tabulation_areas
    type: string
    sql: ${TABLE}.origin_postal_code ;;
  }

  dimension: origin_country_abbrev {
    map_layer_name: countries
    type: string
    sql: ${TABLE}.origin_country_abbrev ;;
  }

  dimension: shelf_life_lost {
    type: string
    sql: ${TABLE}.shelf_life_lost ;;
  }

  dimension: start {
    hidden: yes
    type: number
    sql: ${TABLE}.`start` ;;
  }

  dimension_group: start_date {
    label: "Departure"
    type: time
    convert_tz: no
    timeframes: [
      raw,
      time,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.departed_at ;;
  }

  dimension: stop {
    hidden: yes
    type: number
    sql: ${TABLE}.stop ;;
  }

  # TODO: un-hide when updated to boolean
  dimension: stopped_by_gateway {
    hidden: yes
    type: string
    sql: ${TABLE}.stopped_by_gateway ;;
  }

  dimension_group: updated {
    type: time
    convert_tz: no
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

  dimension: duration_days {
    type: number
    hidden: yes
    sql: ${TABLE}.duration_days ;;
  }

  measure: duration_days_measure {
    label: "Duration in Days (Avg)"
    type: average_distinct
    value_format: "0.###"
    sql_distinct_key: ${id} ;;
    sql: ${duration_days} ;;
  }

  dimension_group: shipment_duration {
    type: duration
    sql_start: ${start_date_raw} ;;
    sql_end: ${end_date_raw} ;;
    intervals: [day, hour, week, minute]
  }

  measure: min_duration {
    type: min
    value_format: "0.###"
    sql: ${duration_days} ;;
  }

  measure: max_duration {
    type: max
    value_format: "0.###"
    sql: ${duration_days} ;;
  }

  measure: 25_perc_duration {
    type: number
    value_format: "0.###"
    sql: percentile(distinct ${TABLE}.duration_days, 0.25) ;;
  }

  measure: 75_perc_duration {
    type: number
    value_format: "0.###"
    sql: percentile(distinct ${TABLE}.duration_days, 0.75) ;;
  }

  measure: med_duration {
    type: number
    value_format: "0.###"
    sql:percentile(distinct ${TABLE}.duration_days, 0.50) ;;
  }

  dimension: origin_country {
    type: string
    map_layer_name: countries
    sql: ${TABLE}.origin_country ;;
  }

  dimension: destination_country {
    type: string
    map_layer_name: countries
    sql: ${TABLE}.destination_country ;;
  }

  dimension: conveyance_1 {
    type: string
    label: "First Conveyance"
    sql: ${TABLE}.conveyance_1 ;;
  }

  dimension: collapsed_conveyances {
    label: "Collapsed Conveyance"
    sql: case when ${conveyance_1} like "%ocean marine%" then "ocean marine" else ${conveyance_1} end ;;
  }

  dimension: conveyance_2 {
    type: string
    label: "Second Conveyance"
    sql: ${TABLE}.conveyance_2 ;;
  }

  measure: avg_shipment_days {
    type: average
    sql: ${days_shipment_duration} ;;
    drill_fields: [company.name,avg_shipment_days]
  }

 dimension: stop_correction_attempted {
    type: yesno
    sql: ${TABLE}.stop_correction_attempted ;;
 }

  dimension: stop_correction_delta {
    type: number
    sql: ${TABLE}.stop_correction_delta ;;
  }

  dimension: has_data {
    type: yesno
    sql: ${TABLE}.has_data ;;
  }

  dimension: auto_origin {
    label: "Shipment Origin Auto-Populated"
    type: yesno
    sql: ${TABLE}.auto_origin ;;
  }

  dimension: auto_destination {
    label: "Shipment Destination Auto-Populated"
    type: yesno
    sql: ${TABLE}.auto_destination ;;
  }

  dimension: has_commodity {
    type: yesno
    sql: ${TABLE}.has_commodity ;;
  }

}
