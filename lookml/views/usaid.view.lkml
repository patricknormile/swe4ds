view: usaid {
  sql_table_name: dbt_flierheimer_silver.usaid ;;
  drill_fields: [id]
  suggestions: no

  dimension: id {
    primary_key: yes
    type: string
    sql: ${TABLE}.id ;;
  }

  dimension: asn_dn_117 {
    type: string
    hidden: yes
    sql: ${TABLE}.asn_dn_117 ;;
  }

  dimension: brand {
    type: string
    sql: ${TABLE}.brand ;;
  }

  dimension: country {
    type: string
    map_layer_name: countries
    sql: ${TABLE}.country ;;
  }

  dimension_group: delivered_to_client_date {
    type: time
    convert_tz: no
    timeframes: [
        raw,
        date,
        week,
        month,
        quarter,
        year
      ]
    sql: ${TABLE}.delivered_to_client_date ;;
  }

  dimension_group: delivery_recorded_date {
    type: time
    convert_tz: no
    timeframes: [
      raw,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.delivery_recorded_date ;;
  }

  dimension: dosage {
    type: string
    sql: ${TABLE}.dosage ;;
  }

  dimension: dosage_form {
    type: string
    sql: ${TABLE}.dosage_form ;;
  }

  dimension: first_line_designation {
    type: string
    sql: ${TABLE}.first_line_designation ;;
  }

  dimension: freight_included_in_commodity_cost {
    type: string
    sql: ${TABLE}.freight_included_in_commodity_cost ;;
  }

  dimension: fulfill_via {
    type: string
    sql: ${TABLE}.fulfill_via ;;
  }

  dimension: item_description {
    type: string
    sql: ${TABLE}.item_description ;;
  }

  dimension: line_item_insurance_usd {
    type: string
    sql: ${TABLE}.line_item_insurance_usd ;;
  }

  dimension: line_item_quantity {
    type: string
    sql: ${TABLE}.line_item_quantity ;;
  }

  dimension: line_item_values {
    type: string
    sql: ${TABLE}.line_item_values ;;
  }

  dimension: managed_by {
    type: string
    sql: ${TABLE}.managed_by ;;
  }

  dimension: manufacturing_site {
    type: string
    sql: ${TABLE}.manufacturing_site ;;
  }

  dimension: molecule_test_type {
    type: string
    sql: ${TABLE}.molecule_test_type ;;
  }

  dimension: pack_price {
    type: string
    sql: ${TABLE}.pack_price ;;
  }

  dimension_group: po_sent_to_vendor_date {
    type: time
    convert_tz: no
    timeframes: [
      raw,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.po_sent_to_vendor_date ;;
  }

  dimension: po_so_num {
    type: string
    sql: ${TABLE}.po_so_num ;;
  }

  dimension_group: pq_first_sent_to_client_date {
    type: time
    convert_tz: no
    timeframes: [
      raw,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.pq_first_sent_to_client_date ;;
  }

  dimension: pq_num {
    type: string
    sql: ${TABLE}.pq_num ;;
  }

  dimension: product_group {
    type: string
    sql: ${TABLE}.product_group ;;
  }

  dimension: project_code {
    type: string
    sql: ${TABLE}.project_code ;;
  }

  dimension_group: scheduled_delivery_date {
    type: time
    convert_tz: no
    timeframes: [
      raw,
      date,
      week,
      month,
      quarter,
      year
    ]
    sql: ${TABLE}.scheduled_delivery_date ;;
  }

  dimension: shipment_mode {
    type: string
    sql: ${TABLE}.shipment_mode ;;
  }

  dimension: sub_classification {
    type: string
    sql: ${TABLE}.sub_classification ;;
  }

  dimension: unit_of_measure_per_pack {
    type: string
    sql: ${TABLE}.unit_of_measure_per_pack ;;
  }

  dimension: unit_price {
    type: string
    sql: ${TABLE}.unit_price ;;
  }

  dimension: vendor {
    type: string
    sql: ${TABLE}.vendor ;;
  }

  dimension: vendor_inco_team {
    type: string
    sql: ${TABLE}.vendor_inco_team ;;
  }

  dimension: weight_kilograms {
    type: string
    sql: ${TABLE}.weight_kilograms ;;
  }

  measure: count {
    type: count
    drill_fields: [id]
  }
}
