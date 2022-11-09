- dashboard: shipment_origindestination_automation_reporting
  title: Shipment Origin/Destination Automation Reporting (LookML)
  layout: newspaper
  preferred_viewer: dashboards-next
  description: ''
  preferred_slug: 8Gk1auZB2uCCEQN6pl2uzf
  elements:
  - name: Cold Chain Shipments with Origin & Destination Auto-Populated
    title: Cold Chain Shipments with Origin & Destination Auto-Populated
    note_state: expanded
    note_display: below
    note_text: |-
      % of shipments with Origin AND Destination set programmatically (out of all auto-created shipments in the same month). Cold Chain market only.

      Note that filtering "Shipment Created Month" by a date range is not inclusive of selected dates (I.e. filtering "from 10/1/22 to 10/31/22" does not include shipments created on Oct 1st or 31st); best to use "is in the month" filter in that case.
    merged_queries:
    - model: parsyl
      explore: insurance
      type: table
      fields: [raw_shipment_count, shipment.created_month]
      fill_fields: [shipment.created_month]
      filters:
        company.market: Cold Chain
        shipment.auto_generated: 'true'
      sorts: [shipment.created_month desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Raw Shipment Count,
          based_on: shipment.id, _kind_hint: measure, measure: raw_shipment_count,
          type: count_distinct, _type_hint: number, id: CZQuc0n0YY}]
      query_timezone: America/Denver
    - model: parsyl
      explore: insurance
      type: table
      fields: [shipment_origindestination_auto_populated_count, shipment.created_month]
      fill_fields: [shipment.created_month]
      filters:
        shipment.auto_destination: 'Yes'
        shipment.auto_origin: 'Yes'
        company.market: Cold Chain
      sorts: [shipment.created_month desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Origin/Destination
            Auto-Populated Count, based_on: shipment.id, _kind_hint: measure, measure: shipment_origindestination_auto_populated_count,
          type: count_distinct, _type_hint: number, id: DYBBpHy0Oj}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment.created_month
        source_field_name: shipment.created_month
    type: looker_donut_multiples
    hidden_fields: []
    series_types: {}
    dynamic_fields: [{category: table_calculation, expression: "${shipment_origindestination_auto_populated_count}/${raw_shipment_count}",
        label: "% of Shipments with Origin and Destination Auto-Populated", value_format: !!null '',
        value_format_name: percent_2, _kind_hint: measure, table_calculation: of_shipments_with_origin_and_destination_auto_populated,
        _type_hint: number, id: dxBcMeIbRp}, {category: table_calculation, expression: "(${raw_shipment_count}-${shipment_origindestination_auto_populated_count})/${raw_shipment_count}",
        label: "% of Shipments with Origin and Destination NOT Auto-Populated", value_format: !!null '',
        value_format_name: percent_2, _kind_hint: measure, table_calculation: of_shipments_with_origin_and_destination_not_auto_populated,
        _type_hint: number, id: Qt2aIuyacO}]
    listen:
    - Shipment Created Month: shipment.created_month
    - Shipment Created Month: shipment.created_month
    row: 6
    col: 0
    width: 12
    height: 13
  - title: Estimate of CS Team Hours Saved Through O/D Automation
    name: Estimate of CS Team Hours Saved Through O/D Automation
    model: parsyl
    explore: insurance
    type: single_value
    fields: [shipment_count_with_auto_od]
    filters:
      shipment.auto_destination: 'Yes'
      shipment.auto_origin: 'Yes'
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count (with
          auto O/D), based_on: shipment.id, _kind_hint: measure, measure: shipment_count_with_auto_od,
        type: count_distinct, _type_hint: number, id: RVGTyyb1RA}, {category: table_calculation,
        expression: "(${shipment_count_with_auto_od}*0.83)/60", label: Estimate of
          CS Team Hours Saved Through O/D Automation, value_format: !!null '', value_format_name: decimal_2,
        _kind_hint: measure, table_calculation: estimate_of_cs_team_hours_saved_through_od_automation,
        _type_hint: number, id: NcvWGDIri7}]
    query_timezone: America/Denver
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Estimate of CS Team Hours Saved via Automation
    defaults_version: 1
    hidden_fields: [shipment_count_with_auto_od]
    note_state: expanded
    note_display: hover
    note_text: Assuming an average of 50 seconds per shipment to set Origin & Destination
      manually
    listen: {}
    row: 6
    col: 12
    width: 6
    height: 2
  - title: Passports NOT Associated with a Facility
    name: Passports NOT Associated with a Facility
    model: parsyl
    explore: insurance
    type: looker_grid
    fields: [device_upload.gateway_id]
    filters:
      device_upload.gateway_model: Passport v1.4
      device_upload.uploaded_date: NOT NULL
      insurance.place_id: 'NULL'
      shipment.id: "-NULL"
      company.market: Cold Chain
    sorts: [device_upload.gateway_id]
    limit: 500
    query_timezone: America/Denver
    show_view_names: false
    show_row_numbers: true
    transpose: false
    truncate_text: true
    hide_totals: false
    hide_row_totals: false
    size_to_fit: true
    table_theme: white
    limit_displayed_rows: false
    enable_conditional_formatting: false
    header_text_alignment: left
    header_font_size: '12'
    rows_font_size: '12'
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    show_sql_query_menu_options: false
    show_totals: true
    show_row_totals: true
    truncate_header: false
    series_labels:
      device_upload.gateway_id: Passport ID
    defaults_version: 1
    note_state: expanded
    note_display: above
    note_text: "List of Passports that have uploaded data for shipments but are not\
      \ currently associated with a Facility. \n\nThe longer this list is, the higher\
      \ the changes of a Destination not getting auto-populated for a shipment when\
      \ it could be (Passport<>Facility associations are an important prerequisite\
      \ for that logic to work)"
    listen: {}
    row: 32
    col: 0
    width: 12
    height: 8
  - name: ''
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Origin & Destination Automation Reporting\n\nThis dashboard highlights\
      \ the metrics used to measure the impact of Origin and Destination automation\
      \ (see [supporting product documentation](https://www.notion.so/parsylhq/Shipment-Origin-Destination-Automation-641eed2b56004d249071e7579882014f#7f33b944368b4b1fb21ffd4874bc3760))\
      \ as well as our ability to set the location of shipping Facilities. \n\n**Functional\
      \ Summary**\n\nThe Origin for a shipment is set based on the “Ship-to” Facility\
      \ for the Trek in that shipment (recorded during fulfillment).\n\nA shipment’\
      s Destination is set (and may be updated) based on the Facility where there\
      \ is an upload via a Passport or Gateway.\n\nA Facility without a location defined\
      \ can still be set as a shipment's Origin or Destination. However, in order\
      \ to support Parsyl business goals, want to ensure that geo-location info is\
      \ known for as many shipments as possible. "
    row: 0
    col: 0
    width: 18
    height: 6
  - name: " (2)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: |-
      ##Cold Chain Shipping Facilities with Location

      The bar chart below shows the proportion of Cold Chain Facilities configured as Shipping Origin and/or Destination that have location set. The current month will show the running count to-date.
    row: 19
    col: 0
    width: 12
    height: 3
  - name: Cold Chain Shipping Facilities with Location
    title: Cold Chain Shipping Facilities with Location
    note_state: expanded
    note_display: below
    note_text: A Facility is considered to have a location if a lat/long coordinate
      pair is set. Note that not all facilities with location will have a street address
      saved.
    merged_queries:
    - model: parsyl
      explore: place
      type: table
      fields: [facility_count_raw, place.created_month]
      fill_fields: [place.created_month]
      filters:
        company.market: Cold Chain
        place.type: facility
      sorts: [place.created_month]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Facility Count-Raw,
          based_on: place.id, _kind_hint: measure, measure: facility_count_raw, type: count_distinct,
          _type_hint: number}]
      query_timezone: America/Denver
    - model: parsyl
      explore: place
      type: table
      fields: [facility_count_with_location, place.created_month]
      fill_fields: [place.created_month]
      filters:
        company.market: Cold Chain
        location.lat_long: "-null"
        place.type: facility
      sorts: [place.created_month desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Facility Count--With
            Location, based_on: place.id, _kind_hint: measure, measure: facility_count_with_location,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: place.created_month
        source_field_name: place.created_month
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: false
    y_axes: [{label: Count, orientation: left, series: [{axisId: running_total_facilities_with_location,
            id: running_total_facilities_with_location, name: Running Total-Facilities
              With Location}, {axisId: running_total_facilities_without_location,
            id: running_total_facilities_without_location, name: Running Total-Facilities
              Without Location}], showLabels: true, showValues: true, unpinAxis: false,
        tickDensity: default, tickDensityCustom: 5, type: linear}]
    show_y_axis_labels: true
    show_y_axis_ticks: true
    y_axis_tick_density: default
    y_axis_tick_density_custom: 5
    show_x_axis_label: true
    x_axis_label: Facility Creation Month
    show_x_axis_ticks: true
    y_axis_scale_mode: linear
    x_axis_reversed: false
    y_axis_reversed: false
    plot_size_by_field: false
    trellis: ''
    stacking: normal
    limit_displayed_rows: false
    legend_position: center
    series_types: {}
    point_style: none
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    hidden_fields: [q1_facility_count, facility_count_raw, facility_count_with_location,
      facilities_with_no_location, running_total_raw_facility_count]
    type: looker_column
    sorts: [place.created_month]
    dynamic_fields: [{category: table_calculation, expression: "${facility_count_raw}-${facility_count_with_location}",
        label: Facilities with No Location, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: facilities_with_no_location, _type_hint: number},
      {category: table_calculation, expression: 'running_total(${facility_count_with_location})',
        label: Running Total-Facilities With Location, value_format: !!null '', value_format_name: !!null '',
        calculation_type: running_total, table_calculation: running_total_facilities_with_location,
        args: [facility_count_with_location], _kind_hint: measure, _type_hint: number},
      {category: table_calculation, expression: 'running_total(${facility_count_raw})',
        label: Running Total-Raw Facility Count, value_format: !!null '', value_format_name: !!null '',
        calculation_type: running_total, table_calculation: running_total_raw_facility_count,
        args: [facility_count_raw], _kind_hint: measure, _type_hint: number}, {category: table_calculation,
        expression: "${running_total_raw_facility_count}-${running_total_facilities_with_location}",
        label: Running Total-Facilities Without Location, value_format: !!null '',
        value_format_name: !!null '', _kind_hint: measure, table_calculation: running_total_facilities_without_location,
        _type_hint: number}]
    listen:
    - Shipping Destination (Yes / No): place.shipping_destination
      Shipping Origin (Yes / No): place.shipping_origin
    - Shipping Destination (Yes / No): place.shipping_destination
      Shipping Origin (Yes / No): place.shipping_origin
    row: 22
    col: 0
    width: 12
    height: 10
  - name: "% of Tabs Assigned to an Origin Facility"
    title: "% of Tabs Assigned to an Origin Facility"
    note_state: expanded
    note_display: below
    note_text: The percentage of Trek Tabs assigned to a Facility upon fulfillment
      (out of all Tabs fulfilled in that month). Practically speaking, Facility assignment
      is a prerequisite for the Origin & Destination automation to work.
    merged_queries:
    - model: parsyl
      explore: device_facility_latest
      type: table
      fields: [device_facility_latest.arrived_month, tab_count_wfacility_set_fulfillment]
      fill_fields: [device_facility_latest.arrived_month]
      filters:
        device_facility_latest.set_at_fulfillment: 'Yes'
      sorts: [device_facility_latest.arrived_month desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Tab Count w/Facility
            Set @ Fulfillment, based_on: device_facility_latest.device_id, _kind_hint: measure,
          measure: tab_count_wfacility_set_fulfillment, type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
    - model: parsyl
      explore: device
      type: table
      fields: [device.associated_month, tab_count]
      fill_fields: [device.associated_month]
      filters:
        device.model: Trek Tab
      sorts: [device.associated_month desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Tab Count, based_on: device.id,
          _kind_hint: measure, measure: tab_count, type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: device.associated_month
        source_field_name: device_facility_latest.arrived_month
    show_value_labels: false
    font_size: 12
    charts_across: 1
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: false
    show_y_axis_labels: true
    show_y_axis_ticks: true
    y_axis_tick_density: default
    y_axis_tick_density_custom: 5
    show_x_axis_label: true
    show_x_axis_ticks: true
    y_axis_scale_mode: linear
    x_axis_reversed: false
    y_axis_reversed: false
    plot_size_by_field: false
    trellis: ''
    stacking: normal
    limit_displayed_rows: false
    legend_position: center
    series_types: {}
    point_style: none
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    type: looker_donut_multiples
    hidden_fields: [tab_count, tab_count_wfacility_set_fulfillment, tab_count_without_facility_set_at_fulfillment]
    dynamic_fields: [{category: table_calculation, expression: "${tab_count}-${tab_count_wfacility_set_fulfillment}",
        label: Tab Count Without Facility Set At Fulfillment, value_format: !!null '',
        value_format_name: !!null '', _kind_hint: measure, table_calculation: tab_count_without_facility_set_at_fulfillment,
        _type_hint: number}, {category: table_calculation, expression: "${tab_count_wfacility_set_fulfillment}/${tab_count}",
        label: "%Tabs With Facility Set At Fulfillment", value_format: !!null '',
        value_format_name: percent_2, _kind_hint: measure, table_calculation: tabs_with_facility_set_at_fulfillment,
        _type_hint: number}, {category: table_calculation, expression: "${tab_count_without_facility_set_at_fulfillment}/${tab_count}",
        label: "%Tabs Without Facility Set at Fulfillment", value_format: !!null '',
        value_format_name: percent_2, _kind_hint: measure, table_calculation: tabs_without_facility_set_at_fulfillment,
        _type_hint: number}]
    listen:
    - Trek Tab Arrived Month: device_facility_latest.arrived_month
    - Trek Tab Arrived Month: device.associated_month
    row: 8
    col: 12
    width: 6
    height: 11
  filters:
  - name: Shipment Created Month
    title: Shipment Created Month
    type: field_filter
    default_value: 2 month
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: insurance
    listens_to_filters: []
    field: shipment.created_month
  - name: Shipping Destination (Yes / No)
    title: Shipping Destination (Yes / No)
    type: field_filter
    default_value: 'Yes'
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: place
    listens_to_filters: []
    field: place.shipping_destination
  - name: Shipping Origin (Yes / No)
    title: Shipping Origin (Yes / No)
    type: field_filter
    default_value: 'Yes'
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: place
    listens_to_filters: []
    field: place.shipping_origin
  - name: Trek Tab Arrived Month
    title: Trek Tab Arrived Month
    type: field_filter
    default_value: 2 month
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: device_facility_latest
    listens_to_filters: []
    field: device_facility_latest.arrived_month
