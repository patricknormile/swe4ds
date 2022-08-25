connection: "databricks_-_main"

include: "/views/**/*.view.lkml"                # include all views in the views/ folder in this project
# include: "/dashboards/**/*.dashboard.lookml"

# include: "/**/*.view.lkml"                 # include all views in this project
# include: "my_dashboard.dashboard.lookml"   # include a LookML dashboard called my_dashboard

# # Select the views that should be a part of this model,
# # and define the joins that connect them together.
#
# explore: order_items {
#   join: orders {
#     relationship: many_to_one
#     sql_on: ${orders.id} = ${order_items.order_id} ;;
#   }
#
#   join: users {
#     relationship: many_to_one
#     sql_on: ${users.id} = ${orders.user_id} ;;
#   }
# }

explore: gateway {
  join: company {
    relationship: many_to_one
    sql_on: ${gateway.company_id} = ${company.id} ;;
  }

  join: container_group {
    relationship: one_to_many
    sql_on: ${company.id} = ${container_group.company_id} ;;
  }
}

explore: data_density_shipment_counts {}

explore: data_density_container_counts {}

explore: data_density_container_counts_non_gh  {}

explore: usaid {}

explore: nfi_import_refusals {}

explore: storage {
  from: device

  join: device_container {
    relationship: one_to_one
    sql_on: ${device_container.device_id} = ${storage.id} ;;
  }

  join: device_temp_recording_runs_storage {
    relationship: one_to_many
    sql_on: ${device_container.device_id} = ${device_temp_recording_runs_storage.device_id} ;;
  }

  join: container_group {
    relationship: many_to_one
    sql_on: ${device_container.container_id} = ${container_group.container_id} ;;
  }

  join: location {
    relationship: many_to_one
    sql_on: ${container_group.location_id} = ${location.id} ;;
  }

  join: container {
    relationship: one_to_one
    sql_on: ${container_group.container_id} = ${container.id} ;;
  }

  join: storage_volatility {
    relationship: one_to_many
    sql_on: ${container_group.container_id} = ${storage_volatility.container_id} ;;
  }

  join: storage_scoring {
    relationship: one_to_many
    sql_on: ${container_group.container_id} = ${storage_scoring.container_id} ;;
  }

  join: temperature_excursion {
    relationship: one_to_many
    sql_on: ${device_container.device_id} = ${temperature_excursion.device_id} ;;
  }

  join: company {
    relationship: one_to_many
    sql_on: ${company.id} = ${container_group.company_id} ;;
  }

  join: device_data {
    relationship: one_to_many
    sql_on: ${storage.id} = ${device_data.device_id} ;;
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

  join: container_group {
    relationship: one_to_one
    sql_on: ${container_group.container_id} = ${container.id} ;;
  }
}

explore: device_profile {
  fields:
  [device_data.pk,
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
    temp_excursion_insurance.polarity_string,
    container_group.container_name,
    container_group.container_type,
    container_group.container_id,
    container_group.group1_type,
    container_group.group2_type,
    container_group.group3_type,
    device_profile.profile_type,
    device_profile.name,
    device_profile.container_id,
    device_profile.industry,
    container.company_id,
    container.make,
    container.model,
    container.created_date,
    container.created_month,
    container.goods_category,
    container.country_state,
    container.monitoring_time_months,
    container.monitoring_time_weeks,
    container.monitoring_time_days,
    avg_exc_per_dev_cnt.exc_per_dev,
    avg_exc_per_dev_cnt.exc_start_date_month,
    avg_exc_per_dev_cnt.container_id,
    company.name,
    storage_scoring.main_severity,
    storage_scoring.recorded_date]


  join: device_data {
    relationship: one_to_many
    sql_on: ${device_data.device_id} = ${device_profile.device_id} ;;
  }

  join: temp_excursion_insurance {
    relationship: one_to_many
    sql_on: ${temp_excursion_insurance.device_id} = ${device_profile.device_id} ;;
  }

  join: container_group {
    relationship: many_to_one
    sql_on: ${container_group.container_id} = ${device_profile.container_id} ;;
  }

  join: container {
    relationship: one_to_one
    sql_on: ${container.id} = ${container_group.container_id} ;;
  }

  join: storage_scoring {
    relationship: one_to_many
    sql_on: ${storage_scoring.container_id} = ${container.id} ;;
  }

  join: avg_exc_per_dev_cnt {
    relationship: many_to_one
    sql_on: ${avg_exc_per_dev_cnt.container_id} = ${container_group.container_id} ;;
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

  join: container_group {
    relationship: one_to_many
    sql_on: ${device_container.container_id} = ${container_group.container_id} ;;
  }

  join: avg_exc_per_dev_cnt {
    relationship: one_to_many
    sql_on: ${container_group.container_id} = ${avg_exc_per_dev_cnt.container_id} ;;
  }

  join: container_data_status {
    relationship: one_to_one
    sql_on: ${container_group.container_id} = ${container_data_status.container_id} ;;
  }

  join: gavi_dos_storage_overall_2_8_time {
    relationship: one_to_many
    sql_on: ${container_group.container_id} = ${gavi_dos_storage_overall_2_8_time.container_id} ;;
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
  fields: [
    insurance.id,
    device_temp_recording_runs.device_id,
    device_temp_recording_runs.started_raw,
    device_temp_recording_runs.started_time,
    device_temp_recording_runs.started_date,
    device_temp_recording_runs.stopped_raw,
    device_temp_recording_runs.stopped_time,
    device_temp_recording_runs.stopped_date,
    device_temp_recording_runs.hours_duration,
    device_temp_recording_runs.minutes_duration,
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
    shipment.destination_country,
    shipment.conveyance_1,
    shipment.auto_generated,
    shipment.cdt_start_tod,
    shipment.cdt_end_tod,
    shipment.cdt_arrival_hour,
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
    temp_excursion_insurance.elapsed_exc_min,
    avg_exc_per_dev.exc_per_dev,
    avg_exc_per_dev.shipment_id,
    avg_exc_per_dev.severity,
    avg_exc_per_dev.alarm_bool,
    company.name,
    company.description,
    company.shipping_experience,
    company.industry,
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
    avg_exc_per_dev_cnt.container_id,
    avg_exc_per_dev_cnt.severity,
    avg_exc_per_dev_cnt.exc_per_dev,
    device_upload.gateway_id,
    device_upload.user_id,
    device_upload.uploaded_date,
    device_upload.uploaded_month,
    device_upload.uploaded_quarter,
    device_upload.uploaded_time,
    device_upload.uploaded_month,
    restaurant_depot_shipments.name,
    restaurant_depot_shipments.name_cleaned,
    stakeholder_mapping.company_name,
    stakeholder_mapping.relationship_type,
    stakeholder_mapping.shipment_id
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
    relationship: many_to_one
    sql_on:  ${shipment_device.shipment_id} = ${shipment.id} ;;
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

  # join: container_data_status {
  #   relationship: many_to_one
  #   sql_on: ${device_container.container_id} = ${container_data_status.container_id} ;;
  # }

  join: avg_exc_per_dev_cnt {
    relationship: many_to_one
    sql_on: ${device_container.container_id} = ${avg_exc_per_dev_cnt.container_id} ;;
    view_label: "Average Excursions per Device (Storage)"
  }

  join: device_upload {
    relationship: many_to_one
    sql_on: ${insurance.id} = ${device_upload.device_id} ;;
  }
}

explore: device {
  label: "Shipments"

  join: shipment_device {
    relationship: one_to_one
    sql_on: ${device.id} = ${shipment_device.device_id} ;;
  }

  join: device_upload {
    relationship: one_to_many
    sql_on: ${device.id} = ${device_upload.device_id} ;;
  }

  join: company_device {
    relationship: one_to_one
    sql_on: ${device.id} = ${company_device.device_id} ;;
  }

  join: device_data {
    relationship: one_to_many
    sql_on: ${device.id} = ${device_data.device_id};;
  }

  join: shipment {
    relationship: many_to_one
    sql_on:  ${shipment_device.shipment_id} = ${shipment.id} ;;
  }

  join: storage_locations_group_expanded {
    relationship: many_to_one
    view_label: ""
    sql_on: ${shipment.origin_id} = ${storage_locations_group_expanded.id} ;;
  }

  join: location {
    relationship: one_to_one
    sql_on: ${storage_locations_group_expanded.location_id} = ${location.id} ;;
  }

  join: shipment_has_excursion {
    relationship: one_to_one
    sql_on: ${shipment.id} = ${shipment_has_excursion.shipment_id} ;;
  }

  join: avg_exc_per_dev {
    relationship: one_to_one
    sql_on: ${shipment.id} = ${avg_exc_per_dev.shipment_id};;
  }

  join: company {
    relationship: many_to_one
    sql_on: ${shipment.company_id} = ${company.id} ;;
  }

  join: stakeholder_mapping {
    relationship: one_to_many
    sql_on: ${shipment.id} = ${stakeholder_mapping.shipment_id} ;;
  }

  join: container_group {
    relationship: one_to_many
    sql_on: ${container_group.container_id} = ${device_container.container_id}  ;;
  }

  join: device_container {
    relationship: one_to_one
    sql_on:  ${device_container.device_id} = ${device.id} ;;
  }

  join: light_excursion {
    relationship: one_to_many
    sql_on: ${shipment_device.device_id} = ${light_excursion.device_id} ;;
    sql_where: ${light_excursion.exc_stop_date_raw} between ${shipment.start_date_raw} and ${shipment.end_date_raw} + '720 hour'::interval ;;
  }

  join: temperature_excursion {
    relationship: one_to_many
    sql_on: ${shipment_device.device_id} = ${temperature_excursion.device_id} ;;
    sql_where: ${temperature_excursion.exc_stop_date_raw} between ${shipment.start_date_raw} and ${shipment.end_date_raw} + '720 hour'::interval ;;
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
