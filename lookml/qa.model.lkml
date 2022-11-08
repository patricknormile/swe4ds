connection: "databricks_-_main"

include: "/views/*.view.lkml"
include: "/dashboards/qbr_qa_version.dashboard.lookml"


explore: temp_excursion_insurance_qa {}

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
    temp_excursion_insurance_qa.avg_elapsed_exc_days,
    temp_excursion_insurance_qa.avg_elapsed_exc_min,
    temp_excursion_insurance_qa.device_id,
    temp_excursion_insurance_qa.exc_id,
    temp_excursion_insurance_qa.severity,
    temp_excursion_insurance_qa.exc_start_date_date,
    temp_excursion_insurance_qa.exc_start_date_month,
    temp_excursion_insurance_qa.exc_start_date_quarter,
    temp_excursion_insurance_qa.exc_start_date_year,
    temp_excursion_insurance_qa.exc_stop_date_time,
    temp_excursion_insurance_qa.exc_stop_date_date,
    temp_excursion_insurance_qa.exc_stop_date_month,
    temp_excursion_insurance_qa.exc_stop_date_quarter,
    temp_excursion_insurance_qa.exc_stop_date_year,
    temp_excursion_insurance_qa.exc_stop_date_time,
    temp_excursion_insurance_qa.elapsed_exc_days,
    temp_excursion_insurance_qa.polarity_string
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

  join: temp_excursion_insurance_qa {
    relationship: one_to_many
    sql_on: ${temp_excursion_insurance_qa.device_id} = ${device_container.device_id} ;;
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
    shipment_qa.id,
    shipment_qa.description,
    shipment_qa.destination,
    shipment_qa.days_shipment_duration,
    shipment_qa.hours_shipment_duration,
    shipment_qa.minutes_shipment_duration,
    shipment_qa.end_date_time,
    shipment_qa.end_date_month,
    shipment_qa.end_date_date,
    shipment_qa.end_date_quarter,
    shipment_qa.end_date_time_of_day,
    shipment_qa.goods,
    shipment_qa.goods_category_cleaned,
    shipment_qa.goods_category_collapsed,
    shipment_qa.has_commodity,
    shipment_qa.name,
    shipment_qa.origin,
    shipment_qa.route,
    shipment_qa.shelf_life_lost,
    shipment_qa.start_date_time,
    shipment_qa.start_date_date,
    shipment_qa.start_date_month,
    shipment_qa.start_date_quarter,
    shipment_qa.duration_days_measure,
    shipment_qa.days_shipment_duration,
    shipment_qa.hours_shipment_duration,
    shipment_qa.min_duration,
    shipment_qa.max_duration,
    shipment_qa.25_perc_duration,
    shipment_qa.75_perc_duration,
    shipment_qa.med_duration,
    shipment_qa.origin_country,
    shipment_qa.origin_lat_long,
    shipment_qa.origin_street_address,
    shipment_qa.origin_locality,
    shipment_qa.origin_region,
    shipment_qa.origin_postal_code,
    shipment_qa.origin_country_abbrev,
    shipment_qa.destination_country,
    shipment_qa.destination_lat_long,
    shipment_qa.destination_street_address,
    shipment_qa.destination_locality,
    shipment_qa.destination_region,
    shipment_qa.destination_postal_code,
    shipment_qa.destination_country_abbrev,
    shipment_qa.created_month,
    shipment_qa.conveyance_1,
    shipment_qa.collapsed_conveyances,
    shipment_qa.auto_generated,
    shipment_qa.cdt_start_tod,
    shipment_qa.cdt_end_tod,
    shipment_qa.cdt_arrival_hour,
    shipment_qa.stop_correction_attempted,
    shipment_qa.auto_origin,
    shipment_qa.auto_destination,
    shipment_qa.insured_value_id,
    shipment_qa.stop_correction_delta,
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
    temp_excursion_insurance_qa.avg_elapsed_exc_min,
    temp_excursion_insurance_qa.avg_elapsed_exc_days,
    temp_excursion_insurance_qa.sum_elapsed_exc_min,
    temp_excursion_insurance_qa.exc_id,
    temp_excursion_insurance_qa.exc_start_date_time,
    temp_excursion_insurance_qa.exc_start_date_date,
    temp_excursion_insurance_qa.exc_start_date_month,
    temp_excursion_insurance_qa.exc_start_date_quarter,
    temp_excursion_insurance_qa.exc_stop_date_time,
    temp_excursion_insurance_qa.exc_stop_date_date,
    temp_excursion_insurance_qa.exc_stop_date_month,
    temp_excursion_insurance_qa.exc_stop_date_quarter,
    temp_excursion_insurance_qa.severity,
    temp_excursion_insurance_qa.polarity_string,
    temp_excursion_insurance_qa.elapsed_exc_min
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

  join: shipment_qa {
    relationship: one_to_one
    sql_on:  ${shipment_device.shipment_id} = ${shipment_qa.id} ;;
  }

  join: device_profile_shipment {
    relationship: one_to_one
    sql_on: ${shipment_qa.id} = ${device_profile_shipment.shipment_id} ;;
  }

  join: device_facility_latest {
    relationship: one_to_one
    sql_on: ${shipment_device.device_id} = ${device_facility_latest.device_id} ;;
  }

  join: goods_or_profile {
    relationship: one_to_one
    sql_on: ${shipment_qa.id} = ${goods_or_profile.id} ;;
  }

  join: shipment_boolean_quals {
    relationship: one_to_one
    sql_on: ${shipment_qa.id} = ${shipment_boolean_quals.shipment_id} ;;
  }

  join: shipment_segment_work {
    relationship: one_to_many
    sql_on: ${insurance.id} = ${shipment_segment_work.device_id} ;;
  }

  join: shipment_scoring {
    relationship: one_to_one
    sql_on: ${shipment_qa.id} = ${shipment_scoring.shipment_id} ;;
  }

  join: restaurant_depot_shipments {
    relationship: one_to_one
    sql_on: ${shipment_qa.id} = ${restaurant_depot_shipments.id} ;;
  }

  join: temp_excursion_insurance_qa {
    view_label: "Temperature Excursion"
    relationship: one_to_many
    sql_on:  ${insurance.id} = ${temp_excursion_insurance_qa.device_id} ;;
  }

  join: shipment_data_status_company_info_revised {
    relationship: one_to_one
    sql_on: ${shipment_qa.id} = ${shipment_data_status_company_info_revised.shipment_id} ;;
    view_label: "Shipment Data Status"
  }

  join: avg_exc_per_dev {
    relationship: one_to_one
    sql_on: ${shipment_qa.id} = ${avg_exc_per_dev.shipment_id} ;;
    view_label: "Average Excursions per Device (Shipments)"
  }

  join: company {
    relationship: one_to_many
    sql_on: ${shipment_qa.company_id} = ${company.id} ;;
  }

  join: stakeholder_mapping {
    relationship: one_to_many
    sql_on: ${shipment_qa.id} = ${stakeholder_mapping.shipment_id};;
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
    sql_on: ${shipment_qa.id} = ${shipment_history.shipment_id} ;;
  }

  join: place {
    relationship: one_to_one
    view_label: "Place"
    sql_on: ${shipment_qa.origin_id} = ${place.id} ;;
  }

  join: location {
    relationship: one_to_one
    sql_on: ${place.location_id} = ${location.id} ;;
  }


}
