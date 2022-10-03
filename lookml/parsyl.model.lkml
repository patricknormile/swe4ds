connection: "databricks_-_main"

include: "/views/**/*.view.lkml"                # include all views in the views/ folder in this project


explore: lineage_facility {
  label: "Lineage Inventory & Facilities"

  join: lineage_inventory {
    relationship: one_to_one
    sql_on: ${lineage_facility.id} = ${lineage_inventory.facility_id} ;;
  }
}

explore: device {
  label: "Passports & Places--Storage"
#note--this is intentionally only catching passports within the device table that have offloads.
  join: company {
    relationship: many_to_one
    sql_on: ${device.company_id} = ${company.id} ;;
  }

  join: place {
    relationship: many_to_one
    sql_on: ${device.place_id} = ${place.id} ;;
  }

  join: location {
    relationship: one_to_one
    sql_on: ${place.location_id} = ${location.id} ;;
  }

  join: device_upload {
    relationship: one_to_many
    sql_on: ${device.id} = ${device_upload.gateway_id} ;;
  }

  join: device_container {
    relationship: many_to_one
    sql_on: ${device_upload.device_id} = ${device_container.device_id} ;;
  }

}

explore: shipment_uploads {
  from: device_upload
  label: "Passports & Places--Shipments"
#note--this is intentionally only catching passports within the device table that have offloads.
  join: device {
    relationship: many_to_one
    sql_on: ${shipment_uploads.gateway_id} = ${device.id} ;;
  }

  join: company {
    relationship: many_to_one
    sql_on: ${device.company_id} = ${company.id} ;;
  }

  join: place {
    relationship: many_to_one
    sql_on: ${device.place_id} = ${place.id} ;;
  }

  join: location {
    relationship: one_to_one
    sql_on: ${place.location_id} = ${location.id} ;;
  }

  join: shipment_device {
    relationship: many_to_one
    sql_on: ${device.id} = ${shipment_device.device_id} ;;
  }
}


explore: data_density_shipment_counts {
  label: "Data Density Funnel-Shipments"
}

explore: data_density_container_counts {
  label: "Data Density Funnel-GH Containers"
}

explore: data_density_container_counts_non_gh  {
  label: "Data Density Funnel-All Containers"
}

explore: usaid {
  label: "USAID"
}

explore: nfi_import_refusals {
  label: "NFI Import Refusals"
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

explore: device_profile {
  label: "Storage"
  fields:
  [ address.street_address,
    address.locality,
    address.region,
    address.postal_code,
    address.country,
    avg_exc_per_dev_cnt.exc_per_dev,
    avg_exc_per_dev_cnt.exc_start_date_month,
    avg_exc_per_dev_cnt.container_id,
    company.name,
    company.market,
    container.company_id,
    container.make,
    container.model,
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
    device_data.pk,
    device_data.datetime_filter,
    device_data.min_temp,
    device_data.max_temp,
    device_data.avg_temp,
    device_data.med_temp,
    device_data.25_perc_temp,
    device_data.75_perc_temp,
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
    temp_excursion_insurance.avg_elapsed_exc_days,
    temp_excursion_insurance.avg_elapsed_exc_min,
    temp_excursion_insurance.device_id,
    temp_excursion_insurance.exc_id,
    temp_excursion_insurance.severity,
    temp_excursion_insurance.exc_start_date_date,
    temp_excursion_insurance.exc_start_date_month,
    temp_excursion_insurance.exc_start_date_quarter,
    temp_excursion_insurance.exc_start_date_year,
    temp_excursion_insurance.exc_stop_date_time,
    temp_excursion_insurance.exc_stop_date_date,
    temp_excursion_insurance.exc_stop_date_month,
    temp_excursion_insurance.exc_stop_date_quarter,
    temp_excursion_insurance.exc_stop_date_year,
    temp_excursion_insurance.exc_stop_date_time,
    temp_excursion_insurance.polarity_string
    ]


  join: device_data {
    relationship: one_to_many
    sql_on: ${device_data.device_id} = ${device_profile.device_id} ;;
  }

  join: device_temp_recording_runs {
    relationship: one_to_many
    sql_on: ${device_profile.device_id} = ${device_temp_recording_runs.device_id} ;;
  }

  join: temp_excursion_insurance {
    relationship: one_to_many
    sql_on: ${temp_excursion_insurance.device_id} = ${device_profile.device_id} ;;
  }

  join: container_place {
    relationship: many_to_one
    sql_on: ${container_place.container_id} = ${device_profile.container_id} ;;
  }

  join: container {
    relationship: one_to_one
    sql_on: ${container.id} = ${container_place.container_id} ;;
  }

  join: device_container {
    relationship:  one_to_many
    sql_on: ${container.id} = ${device_container.container_id} ;;
  }

  join: device {
    relationship:  one_to_one
    sql_on: ${device_container.device_id} = ${device.id} ;;
  }

  join: container_boolean_quals {
    relationship: one_to_one
    sql_on: ${container.id} = ${container_boolean_quals.container_id} ;;
  }

  join: storage_volatility {
    relationship: one_to_many
    sql_on: ${container_place.container_id} = ${storage_volatility.container_id} ;;
  }

  join: storage_scoring {
    relationship: one_to_many
    sql_on: ${container_place.container_id} = ${storage_scoring.container_id} ;;
  }

  join: location {
    relationship: one_to_one
    sql_on: ${container_place.location_id} = ${location.id} ;;
  }

  join: address {
    relationship: one_to_one
    sql_on: ${location.address_id} = ${address.id} ;;
  }

  join: avg_exc_per_dev_cnt {
    relationship: many_to_one
    sql_on: ${avg_exc_per_dev_cnt.container_id} = ${container_place.container_id} ;;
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
  from: device
  label: "Shipments"
  fields: [
    avg_exc_per_dev.exc_per_dev,
    avg_exc_per_dev.shipment_id,
    avg_exc_per_dev.severity,
    avg_exc_per_dev.alarm_bool,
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
    device_facility_latest.arrived_date,
    device_facility_latest.arrived_month,
    device_facility_latest.place_id,
    device_facility_latest.set_at_fulfillment,
    device_temp_recording_runs.device_id,
    device_temp_recording_runs.started_raw,
    device_temp_recording_runs.started_time,
    device_temp_recording_runs.started_date,
    device_temp_recording_runs.stopped_raw,
    device_temp_recording_runs.stopped_time,
    device_temp_recording_runs.stopped_date,
    device_temp_recording_runs.hours_duration,
    device_temp_recording_runs.minutes_duration,
    device_upload.gateway_id,
    device_upload.user_id,
    device_upload.uploaded_date,
    device_upload.uploaded_month,
    device_upload.uploaded_quarter,
    device_upload.uploaded_time,
    device_upload.uploaded_month,
    device_upload.gateway_model,
    device_profile_shipment.profile_type,
    goods_or_profile.commodity_check,
    insurance.id,
    insurance.make,
    insurance.model,
    insurance.place_id,
    insurance.associated_date,
    insurance.associated_week,
    insurance.associated_month,
    insurance.associated_year,
    restaurant_depot_shipments.name,
    restaurant_depot_shipments.name_cleaned,
    shipment_segment_work.shipment_id,
    shipment_segment_work.device_id,
    shipment_segment_work.severity,
    shipment_segment_work.excursion_timing,
    shipment_scoring.main_severity,
    shipment_scoring.main_severity_measure,
    shipment.id,
    shipment.description,
    shipment.destination,
    shipment.end_date_time,
    shipment.end_date_month,
    shipment.end_date_date,
    shipment.end_date_quarter,
    shipment.end_date_time_of_day,
    shipment.goods,
    shipment.goods_category_cleaned,
    shipment.name,
    shipment.origin,
    shipment.route,
    shipment.shelf_life_lost,
    shipment.start_date_time,
    shipment.start_date_date,
    shipment.start_date_month,
    shipment.start_date_quarter,
    shipment.duration_days_measure,
    shipment.days_shipment_duration,
    shipment.hours_shipment_duration,
    shipment.min_duration,
    shipment.max_duration,
    shipment.25_perc_duration,
    shipment.75_perc_duration,
    shipment.med_duration,
    shipment.origin_country,
    shipment.origin_lat_long,
    shipment.origin_street_address,
    shipment.origin_locality,
    shipment.origin_region,
    shipment.origin_postal_code,
    shipment.origin_country_abbrev,
    shipment.destination_country,
    shipment.destination_lat_long,
    shipment.destination_street_address,
    shipment.destination_locality,
    shipment.destination_region,
    shipment.destination_postal_code,
    shipment.destination_country_abbrev,
    shipment.created_month,
    shipment.conveyance_1,
    shipment.auto_generated,
    shipment.cdt_start_tod,
    shipment.cdt_end_tod,
    shipment.cdt_arrival_hour,
    shipment.stop_correction_attempted,
    shipment.auto_origin,
    shipment.auto_destination,
    shipment.insured_value_id,
    shipment_boolean_quals.has_conveyance,
    shipment_boolean_quals.has_data,
    shipment_boolean_quals.has_destination,
    shipment_boolean_quals.has_goods,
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
    shipment_boolean_quals.has_conveyance,
    shipment_boolean_quals.has_data,
    shipment_boolean_quals.has_destination,
    shipment_boolean_quals.has_goods,
    shipment_boolean_quals.has_origin,
    shipment_boolean_quals.has_stop_correction,
    stakeholder_mapping.company_name,
    stakeholder_mapping.relationship_type,
    stakeholder_mapping.shipment_id,
    temp_excursion_insurance.avg_elapsed_exc_min,
    temp_excursion_insurance.avg_elapsed_exc_days,
    temp_excursion_insurance.sum_elapsed_exc_min,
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
    temp_excursion_insurance.polarity_string,
    temp_excursion_insurance.elapsed_exc_min
  ]
  symmetric_aggregates: yes

  join: device_temp_recording_runs {
    relationship: one_to_many
    sql_on: ${insurance.device_id_med} = ${device_temp_recording_runs.device_id} ;;
  }

  join: shipment_device {
    relationship: one_to_one
    sql_on: ${insurance.id} = ${shipment_device.device_id} ;;
    view_label: ""
  }

  join: shipment {
    relationship: one_to_one
    sql_on:  ${shipment_device.shipment_id} = ${shipment.id} ;;
  }

  join: device_profile_shipment {
    relationship: one_to_one
    sql_on: ${shipment.id} = ${device_profile_shipment.shipment_id} ;;
  }

  join: device_facility_latest {
    relationship: one_to_one
    sql_on: ${shipment_device.device_id} = ${device_facility_latest.device_id} ;;
  }

  join: goods_or_profile {
    relationship: one_to_one
    sql_on: ${shipment.id} = ${goods_or_profile.id} ;;
  }

  join: shipment_boolean_quals {
    relationship: one_to_one
    sql_on: ${shipment.id} = ${shipment_boolean_quals.shipment_id} ;;
  }

  join: shipment_segment_work {
    relationship: one_to_many
    sql_on: ${insurance.id} = ${shipment_segment_work.device_id} ;;
  }

  join: shipment_scoring {
    relationship: one_to_one
    sql_on: ${shipment.id} = ${shipment_scoring.shipment_id} ;;
  }

  join: restaurant_depot_shipments {
    relationship: one_to_one
    sql_on: ${shipment.id} = ${restaurant_depot_shipments.id} ;;
  }

  join: temp_excursion_insurance {
    view_label: "Temperature Excursion"
    relationship: one_to_many
    sql_on:  ${insurance.id} = ${temp_excursion_insurance.device_id} ;;
  }

  join: shipment_data_status_company_info_revised {
    relationship: one_to_one
    sql_on: ${shipment.id} = ${shipment_data_status_company_info_revised.shipment_id} ;;
    view_label: "Shipment Data Status"
  }

  join: avg_exc_per_dev {
    relationship: one_to_one
    sql_on: ${shipment.id} = ${avg_exc_per_dev.shipment_id} ;;
    view_label: "Average Excursions per Device (Shipments)"
  }

  join: company {
    relationship: one_to_many
    sql_on: ${shipment.company_id} = ${company.id} ;;
  }

  join: stakeholder_mapping {
    relationship: one_to_many
    sql_on: ${shipment.id} = ${stakeholder_mapping.shipment_id};;
  }

  join: alarm_pct_company {
    relationship: one_to_one
    sql_on: ${company.id} = ${alarm_pct_company.company_id} ;;
  }

  join: device_data {
    relationship: one_to_many
    sql_on:  ${insurance.id} = ${device_data.device_id} ;;
  }

  join: device_container {
    relationship: one_to_one
    sql_on: ${insurance.id} = ${device_container.device_id} ;;
    view_label: ""
  }

  join: avg_exc_per_dev_cnt {
    relationship: many_to_one
    sql_on: ${device_container.container_id} = ${avg_exc_per_dev_cnt.container_id} ;;
    view_label: "Average Excursions per Device (Storage)"
  }

  join: device_upload {
    relationship: many_to_one
    sql_on: ${insurance.id} = ${device_upload.device_id} ;;
  }

  join: gateway {
    relationship: one_to_one
    sql_on: ${insurance.id} = ${gateway.id} ;;
  }

  join: shipment_history {
    relationship: one_to_many
    sql_on: ${shipment.id} = ${shipment_history.shipment_id} ;;
  }

  join: place {
    relationship: one_to_one
    view_label: "Place"
    sql_on: ${shipment.origin_id} = ${place.id} ;;
  }

  join: location {
    relationship: one_to_one
    sql_on: ${place.location_id} = ${location.id} ;;
  }


}

explore: action {
  label: "Actions"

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
