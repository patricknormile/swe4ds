connection: "databricks_-_main"

include: "/views/**/*.view.lkml"
include: "/dashboards/*.dashboard.lookml" # include all views in the views/ folder in this project


explore: lineage_facility {
  label: "Lineage Inventory & Facilities"

  join: lineage_inventory {
    relationship: one_to_many
    sql_on: ${lineage_facility.id} = ${lineage_inventory.facility_id} ;;
  }
}

explore: bls_producer_price_index{
  label: "Bureau of Labor Statistics Producer Price Index"
}

explore: arm_chile_peru_lhf_cause {}

explore: arm_chile_peru_lhf_technical_rate {}

explore: arm_chile_peru_lhf_predictions {
  label: "ARM Chile Low-Hanging Fruit"

  join: arm_chile_peru_lhf_confidence {
    relationship:  many_to_one
    sql_on: ${arm_chile_peru_lhf_predictions.product}  = ${arm_chile_peru_lhf_confidence.product} ;;
  }
}

explore: device_facility_latest {
  label: "Facility Assignment Tracking"
}

explore: device {
  label: "Device Info-Standalone"
}

explore: usaid {
  label: "USAID"
}

explore: nfi_import_refusals {
  label: "NFI Import Refusals"
}

explore: place {

  join: location {
    relationship: one_to_one
    sql_on: ${place.location_id} = ${location.id} ;;
  }

  join: shipment {
    relationship: one_to_many
    sql_on: ${place.id} = ${shipment.origin_id} ;;
  }

  join: company {
    relationship: many_to_one
    sql_on: ${shipment.company_id} = ${company.id} ;;
  }
}

explore: shipment_data_status_company_info_revised {
  label: "Offload Tracking"

  join: shipment {
    relationship: one_to_one
    sql_on: ${shipment_data_status_company_info_revised.shipment_id} = ${shipment.id} ;;
  }

  join: company {
    relationship: many_to_one
    sql_on: ${shipment.company_id} = ${company.id} ;;
  }

  join: shipment_device {
    relationship: one_to_many
    sql_on: ${shipment_data_status_company_info_revised.shipment_id} = ${shipment_device.shipment_id} ;;
  }

  join: device_container {
    relationship: one_to_one
    sql_on: ${shipment_device.device_id} = ${device_container.device_id} ;;
  }

  join: container {
    relationship: one_to_many
    sql_on:  ${device_container.container_id} = ${container.id};;
  }

  join: container_data_status {
    relationship: one_to_many
    sql_on: ${container_data_status.container_id} = ${device_container.container_id} ;;
  }

  join: container_place {
    relationship: one_to_one
    sql_on: ${container_place.container_id} = ${container.id} ;;
  }
}

explore: container {
  label: "Storage"
  fields:
  [ address.street_address,
    address.locality,
    address.region,
    address.postal_code,
    address.country,
    company.name,
    company.market,
    container.company_id,
    container.make,
    container.model,
    container.serial,
    container.type_normalized,
    container.created_date,
    container.created_month,
    container.goods_category,
    container.country_state,
    container.has_data,
    container.monitoring_time_months,
    container.monitoring_time_weeks,
    container.monitoring_time_days,
    container_boolean_quals.has_data,
    container_boolean_quals.has_location,
    container_boolean_quals.has_make,
    container_boolean_quals.has_model,
    container_boolean_quals.has_profile,
    container_place.container_name,
    container_place.container_type,
    container_place.container_id,
    container_place.place1_type,
    container_place.container_type,
    container_place.place1_name,
    container_place.place3_name,
    container_place.place2_name,
    container_place.place2_type,
    container_place.place3_type,
    device.type,
    device.model,
    device.make,
    device.id,
    device_data.pk,
    device_data.datetime_filter,
    device_data.min_temp,
    device_data.max_temp,
    device_data.avg_temp,
    device_data.med_temp,
    device_data.25_perc_temp,
    device_data.75_perc_temp,
    device_data.95_perc_temp,
    device_data.5_perc_temp,
    device_data.90_perc_temp,
    device_data.10_perc_temp,
    device_data.temperature,
    device_data.recorded_date,
    device_data.recorded_month,
    device_data.recorded_year,
    device_data.recorded_quarter,
    device_data.humidity,
    device_data.earliest_date,
    device_data.latest_date,
    device_profile.profile_type,
    device_profile.name,
    device_profile.container_id,
    device_profile.market,
    device_temp_recording_runs.hours_duration,
    device_upload.uploaded_date,
    device_upload.uploaded_month,
    device_upload.gateway_id,
    device_upload.user_id,
    device_upload.gateway_model,
    humidity_excursion.id,
    humidity_excursion.maximum,
    humidity_excursion.mean,
    humidity_excursion.median,
    humidity_excursion.minimum,
    humidity_excursion.polarity,
    humidity_excursion.severity,
    humidity_excursion.start_time_raw,
    humidity_excursion.start_time_date,
    humidity_excursion.start_time_week,
    humidity_excursion.start_time_month,
    humidity_excursion.start_time_quarter,
    humidity_excursion.start_time_year,
    humidity_excursion.stop_time_raw,
    humidity_excursion.stop_time_date,
    humidity_excursion.stop_time_week,
    humidity_excursion.stop_time_month,
    humidity_excursion.stop_time_quarter,
    humidity_excursion.stop_time_year,
    humidity_excursion.days_excursion_duration,
    humidity_excursion.hours_excursion_duration,
    humidity_excursion.minutes_excursion_duration,
    location.location_type,
    location.lat_long,
    storage_scoring.container_id,
    storage_scoring.device_id,
    storage_scoring.recorded_date,
    storage_scoring.recorded_month,
    storage_scoring.recorded_week,
    storage_scoring.recorded_year,
    storage_scoring.main_severity,
    storage_scoring.recorded_date,
    storage_volatility.recorded_date,
    storage_volatility.recorded_month,
    storage_volatility.recorded_week,
    storage_volatility.recorded_year,
    storage_volatility.weekly_rating,
    storage_volatility.container_id,
    temperature_excursion.device_id,
    temperature_excursion.exc_id,
    temperature_excursion.severity,
    temperature_excursion.polarity,
    temperature_excursion.exc_start_date_date,
    temperature_excursion.exc_start_date_week,
    temperature_excursion.exc_start_date_month,
    temperature_excursion.exc_start_date_quarter,
    temperature_excursion.exc_start_date_year,
    temperature_excursion.exc_stop_date_time,
    temperature_excursion.exc_stop_date_date,
    temperature_excursion.exc_stop_date_month,
    temperature_excursion.exc_stop_date_quarter,
    temperature_excursion.exc_stop_date_year,
    temperature_excursion.exc_stop_date_time,
    temperature_excursion.days_excursion_duration,
    temperature_excursion.hours_excursion_duration,
    temperature_excursion.minutes_excursion_duration
    ]

  join: device_container {
    relationship: one_to_many
    sql_on: ${container.id} = ${device_container.container_id} ;;
  }

  join: device {
    relationship: one_to_one
    sql_on: ${device_container.device_id} = ${device.id} ;;
  }

  join: container_place {
    relationship: many_to_one
    sql_on: ${container_place.container_id} = ${device_container.container_id} ;;
  }

  join: device_data {
    relationship: one_to_many
    sql_on: ${device_data.device_id} = ${device_container.device_id} ;;
  }

  join: device_profile {
    relationship:  one_to_one
    sql_on: ${device_container.device_id} = ${device_profile.device_id} ;;
  }

  join: device_temp_recording_runs {
    relationship: one_to_many
    sql_on: ${device_container.device_id} = ${device_temp_recording_runs.device_id} ;;
  }

  join: temperature_excursion {
    relationship: one_to_many
    sql_on: ${temperature_excursion.device_id} = ${device_container.device_id} ;;
  }

  join: humidity_excursion {
    relationship: one_to_many
    sql_on: ${humidity_excursion.device_id} = ${device_container.device_id} ;;
  }

  join: device_upload {
    relationship: one_to_many
    sql_on: ${device_container.device_id} = ${device_upload.device_id} ;;
  }

  join: container_boolean_quals {
    relationship: one_to_one
    sql_on: ${device_container.container_id} = ${container_boolean_quals.container_id} ;;
  }

  join: storage_volatility {
    relationship: one_to_many
    sql_on: ${device_container.container_id} = ${storage_volatility.container_id} ;;
  }

  join: storage_scoring {
    relationship: one_to_many
    sql_on: ${device_container.container_id} = ${storage_scoring.container_id} ;;
  }

  join: location {
    relationship: one_to_one
    sql_on: ${container_place.location_id} = ${location.id} ;;
  }

  join: address {
    relationship: one_to_one
    sql_on: ${location.address_id} = ${address.id} ;;
  }

  join: company {
    relationship: many_to_one
    sql_on: ${container.company_id} = ${company.id} ;;
  }

}

explore: gavi_dos_devices {
  label: "GAVI/DOS Reporting Info"

  join: shipment_device {
    relationship: one_to_one
    sql_on: ${gavi_dos_devices.device_id} = ${shipment_device.device_id} ;;
  }

  join: device_container {
    relationship: one_to_one
    sql_on:${gavi_dos_devices.device_id} = ${device_container.device_id} ;;
  }

  join: container_place {
    relationship: one_to_many
    sql_on: ${device_container.container_id} = ${container_place.container_id} ;;
  }

  join: avg_exc_per_dev_cnt {
    relationship: one_to_many
    sql_on: ${container_place.container_id} = ${avg_exc_per_dev_cnt.container_id} ;;
  }

  join: container_data_status {
    relationship: one_to_one
    sql_on: ${container_place.container_id} = ${container_data_status.container_id} ;;
  }

  join: container {
    relationship: one_to_one
    sql_on: ${container.id} = ${container_place.container_id} ;;
  }

  join: gavi_dos_storage_overall_2_8_time {
    relationship: one_to_many
    sql_on: ${container_place.container_id} = ${gavi_dos_storage_overall_2_8_time.container_id} ;;
  }

  join: shipment {
    relationship: one_to_one
    sql_on: ${shipment_device.shipment_id} = ${shipment.id} ;;
  }

  join: avg_exc_per_dev {
    relationship: one_to_many
    sql_on: ${shipment.id} = ${avg_exc_per_dev.shipment_id};;
  }

  join: shipment_data_status_company_info_revised {
    relationship: one_to_one
    sql_on: ${shipment.id} = ${shipment_data_status_company_info_revised.shipment_id} ;;
  }

  join: gavi_dos_shipment_2_8_time {
    relationship: one_to_many
    sql_on: ${shipment.id} = ${gavi_dos_shipment_2_8_time.shipment_id} ;;
  }

  join: temperature_excursion {
    relationship: one_to_many
    sql_on: ${gavi_dos_devices.device_id} = ${temperature_excursion.device_id} ;;
  }

  join: device_data {
    relationship: one_to_many
    sql_on:  ${gavi_dos_devices.device_id} = ${device_data.device_id} ;;
  }

}

explore: insurance {
  from: shipment_unified
  label: "Shipments"
  fields: [
    company.name,
    company.description,
    company.shipping_experience,
    company.market,
    company.is_insured,
    company.created_date,
    company.created_month,
    device_data.pk,
    device_data.datetime_filter,
    device_data.min_temp,
    device_data.max_temp,
    device_data.avg_temp,
    device_data.med_temp,
    device_data.25_perc_temp,
    device_data.75_perc_temp,
    device_data.temperature,
    device_data.event_datetime_date,
    device_data.event_datetime_time,
    device_data.humidity,
    device_data.evt_device_mode_to_shipment,
    device_data.evt_device_mode_to_storage,
    device_data.evt_mode_switch_to_shipment,
    device_data.evt_mode_switch_to_storage,
    device_upload.gateway_id,
    device_upload.user_id,
    device_upload.uploaded_date,
    device_upload.uploaded_month,
    device_upload.uploaded_quarter,
    device_upload.uploaded_time,
    device_upload.uploaded_month,
    device_upload.gateway_model,
    device_profile_shipment.profile_type,
    restaurant_depot_shipments.name,
    restaurant_depot_shipments.name_cleaned,
    shipment_segment_work.shipment_id,
    shipment_segment_work.device_id,
    shipment_segment_work.severity,
    shipment_segment_work.excursion_timing,
    shipment_scoring.main_severity,
    shipment_scoring.main_severity_measure,
    insurance.id,
    insurance.description,
    insurance.destination,
    insurance.days_shipment_duration,
    insurance.hours_shipment_duration,
    insurance.minutes_shipment_duration,
    insurance.end_date_time,
    insurance.end_date_month,
    insurance.end_date_date,
    insurance.end_date_quarter,
    insurance.end_date_time_of_day,
    insurance.goods,
    insurance.goods_category_cleaned,
    insurance.goods_category_collapsed,
    insurance.had_claim,
    insurance.had_excursion,
    insurance.has_commodity,
    insurance.name,
    insurance.market,
    insurance.origin,
    insurance.route,
    insurance.shelf_life_lost,
    insurance.start_date_time,
    insurance.start_date_date,
    insurance.start_date_month,
    insurance.start_date_quarter,
    insurance.days_shipment_duration,
    insurance.hours_shipment_duration,
    insurance.origin_country,
    insurance.origin_lat_long,
    insurance.origin_street_address,
    insurance.origin_locality,
    insurance.origin_region_full,
    insurance.origin_region_code,
    insurance.origin_postal_code,
    insurance.origin_country_code,
    insurance.destination_country,
    insurance.destination_type,
    insurance.destination_lat_long,
    insurance.destination_street_address,
    insurance.destination_locality,
    insurance.destination_region_full,
    insurance.destination_region_code,
    insurance.destination_postal_code,
    insurance.destination_country_code,
    insurance.created_month,
    insurance.conveyance_1,
    insurance.conveyance_model,
    insurance.collapsed_conveyances,
    insurance.auto_generated,
    insurance.cdt_start_tod,
    insurance.cdt_end_tod,
    insurance.cdt_stop_hour,
    insurance.auto_origin,
    insurance.auto_destination,
    insurance.insured_value_id,
    insurance.data_source,
    insurance.has_stopped,
    insurance.id,
    insurance.stopped_by_gateway,
    insurance.world_region,
    insurance.route_country,
    shipment_boolean_quals.has_conveyance,
    shipment_boolean_quals.has_data,
    shipment_boolean_quals.has_destination,
    shipment_boolean_quals.has_commodity,
    shipment_boolean_quals.has_origin,
    shipment_boolean_quals.has_stop_correction,
    shipment_boolean_quals.has_start_time,
    shipment_boolean_quals.has_end_time,
    shipment_history.shipment_id,
    shipment_history.user_id,
    shipment_history.client_id,
    shipment_history.created_date,
    shipment_history.created_week,
    shipment_history.created_month,
    shipment_history.created_year,
    stakeholder_mapping.company_name,
    stakeholder_mapping.relationship_type,
    stakeholder_mapping.shipment_id,
    temp_excursion_insurance.days_excursion_duration,
    temp_excursion_insurance.hours_excursion_duration,
    temp_excursion_insurance.minutes_excursion_duration,
    temp_excursion_insurance.exc_id,
    temp_excursion_insurance.exc_start_date_time,
    temp_excursion_insurance.exc_start_date_date,
    temp_excursion_insurance.exc_start_date_month,
    temp_excursion_insurance.exc_start_date_quarter,
    temp_excursion_insurance.exc_stop_date_time,
    temp_excursion_insurance.exc_stop_date_date,
    temp_excursion_insurance.exc_stop_date_month,
    temp_excursion_insurance.exc_stop_date_quarter,
    temp_excursion_insurance.severity,
    temp_excursion_insurance.polarity
  ]
  symmetric_aggregates: yes

  join: temp_excursion_insurance {
    view_label: "Temperature Excursion"
    relationship: one_to_many
    sql_on:  ${insurance.parsyl_id} = ${temp_excursion_insurance.shipment_id} ;;
  }

  join: company {
    relationship: many_to_one
    sql_on: ${insurance.company_id} = ${company.id} ;;
  }


  join: stakeholder_mapping {
    relationship: one_to_many
    sql_on: ${insurance.parsyl_id} = ${stakeholder_mapping.shipment_id};;
  }

  join: device_profile_shipment {
    relationship: one_to_one
    sql_on: ${insurance.parsyl_id} = ${device_profile_shipment.shipment_id} ;;
  }

  join: shipment_boolean_quals {
    relationship: one_to_one
    sql_on: ${insurance.parsyl_id} = ${shipment_boolean_quals.shipment_id} ;;
  }

  join: shipment_segment_work {
    relationship: one_to_many
    sql_on: ${insurance.parsyl_id} = ${shipment_segment_work.shipment_id} ;;
  }

  join: shipment_scoring {
    relationship: one_to_one
    sql_on: ${insurance.parsyl_id} = ${shipment_scoring.shipment_id} ;;
  }

  join: restaurant_depot_shipments {
    relationship: one_to_one
    sql_on: ${insurance.parsyl_id} = ${restaurant_depot_shipments.id} ;;
  }

  join: shipment_data_status_company_info_revised {
    relationship: one_to_one
    sql_on: ${insurance.parsyl_id} = ${shipment_data_status_company_info_revised.shipment_id} ;;
    view_label: "Shipment Data Status"
  }

  join: alarm_pct_company {
    relationship: one_to_one
    sql_on: ${company.id} = ${alarm_pct_company.company_id} ;;
  }

  join: device_data {
    relationship: one_to_many
    sql_on:  ${device_profile_shipment.device_id} = ${device_data.device_id} ;;
  }

  join: device_upload {
    relationship: many_to_one
    sql_on: ${device_profile_shipment.device_id} = ${device_upload.device_id} ;;
  }

  join: shipment_history {
    relationship: one_to_many
    sql_on: ${insurance.parsyl_id} = ${shipment_history.shipment_id} ;;
  }

}


explore: action {
  label: "Actions-Cold Chain"

  join: company {
    relationship: many_to_one
    sql_on: ${action.company_id} = ${company.id} ;;
  }

  join: user {
    relationship: many_to_one
    sql_on: ${action.user_id} = ${user.id} ;;
  }

  join: container {
    relationship: many_to_one
    sql_on: ${action.container_id} = ${container.id} ;;
  }
}

explore: action_gavi_dos {
  from: action
  label: "Actions-GAVI/DOS"


  join: company {
    relationship: many_to_one
    sql_on: ${company.id} = ${action_gavi_dos.company_id} ;;
  }

  join: container {
    relationship: many_to_one
    sql_on: ${action_gavi_dos.container_id} = ${container.id};;
  }

  join: device_container {
    relationship: one_to_one
    sql_on: ${container.id} = ${device_container.container_id} ;;
  }

  join: gavi_dos_devices {
    relationship: one_to_one
    sql_on: ${device_container.device_id} = ${gavi_dos_devices.device_id} ;;
  }

}
explore: device_data {
  label: "Device Data"

  always_filter: {
    filters: [datetime_filter: "this month"]
  }

  join: device {
    relationship: many_to_one
    sql_on: ${device_data.device_id} = ${device.id} ;;
  }

  join: company {
    relationship: many_to_one
    sql_on: ${device.company_id} = ${company.id} ;;
  }

  join: shipment_device {
    relationship: many_to_one
    sql_on: ${device.id} = ${shipment_device.device_id} ;;
  }

  join: shipment {
    relationship: many_to_one
    sql_on: ${shipment_device.shipment_id} = ${shipment.id} ;;
  }

  join: product_profile {
    relationship: many_to_one
    sql_on: ${device_data.profile_id} = ${product_profile.profile_id} ;;
  }
}


explore: consolidated_billing_and_usage  {
  label: "Billing"
}

explore: billing_aws  {
  label: "Billing (AWS)"
}

explore: billing_databricks  {
  label: "Billing (Databricks)"
}

explore: carrier_shipments {
  label: "Carrier Shipments"
}

explore: carrier_storage {
  label: "Carrier Storage"
}

explore: skycell_shipment {
  label: "Skycell Shipments"
}
