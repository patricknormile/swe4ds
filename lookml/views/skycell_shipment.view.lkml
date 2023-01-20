view: skycell_shipment {
  sql_table_name: `parsyl`.`prod_silver`.skycell_shipment ;;
  suggestions: no

  dimension: air_line_name {
    type: string
    sql: ${TABLE}.AirLine_Name ;;
  }

  dimension: conveyance {
    type: string
    sql: ${TABLE}.conveyance ;;
  }

  dimension: ct_number {
    type: string
    sql: ${TABLE}.CT_number ;;
  }

  dimension: customer {
    type: string
    sql: ${TABLE}.Customer ;;
  }

  dimension_group: end {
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
    sql: ${TABLE}.end_time ;;
  }

  dimension: iata_destination {
    type: string
    sql: ${TABLE}.IATA_Destination ;;
  }

  dimension: iata_origin {
    type: string
    sql: ${TABLE}.IATA_Origin ;;
  }

  dimension: mawb_no {
    type: string
    sql: ${TABLE}.MAWB_No ;;
  }

  dimension: measurement_timestamp_count {
    type: number
    sql: ${TABLE}.Measurement_Timestamp_Count ;;
  }

  dimension: origin {
    type: string
    sql: ${TABLE}.Origin ;;
  }

  dimension: pct_internal_above_range {
    type: number
    sql: ${TABLE}.pct_internal_above_range ;;
  }

  dimension: pct_internal_below_range {
    type: number
    sql: ${TABLE}.pct_internal_below_range ;;
  }

  dimension: pct_internal_within_range {
    type: number
    sql: ${TABLE}.pct_internal_within_range ;;
  }

  dimension: pharma_company {
    type: string
    sql: ${TABLE}.Pharma_Company ;;
  }

  dimension: serial_number {
    type: string
    sql: ${TABLE}.Serial_Number ;;
  }

  dimension_group: start {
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
    sql: ${TABLE}.start_time ;;
  }

  dimension: temp_range_high {
    type: number
    sql: ${TABLE}.temp_range_high ;;
  }

  dimension: temp_range_low {
    type: number
    sql: ${TABLE}.temp_range_low ;;
  }

  dimension: type {
    type: string
    sql: ${TABLE}.Type ;;
  }

  measure: count {
    type: count
    drill_fields: [air_line_name]
  }
}
