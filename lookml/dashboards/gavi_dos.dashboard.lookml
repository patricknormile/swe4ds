- dashboard: test
  title: Test
  layout: newspaper
  preferred_viewer: dashboards-next
  tile_size: 100

  filters:

  elements:
    - name: hello_world
      type: looker_column
- dashboard: gavidos_reporting_but_like_the_real_one
  title: GAVI/DOS Reporting but like the real one
  layout: newspaper
  preferred_viewer: dashboards-next
  description: ''
  preferred_slug: ed4ftjuIS2TyWant7yNRri
  elements:
  - name: Section 2b-Device Offload Tracking-by Shipment & Container, Monthly
    type: text
    title_text: Section 2b-Device Offload Tracking-by Shipment & Container, Monthly
    body_text: "This section tracks devices offloading data by shipment and container,\
      \ and monthly. \n\nThe first bar chart tracks the total number of devices assigned\
      \ to all shipments arriving in the indicated month (the blue bar), and the total\
      \ number of devices successfully offloading data (the gold bar). \n\nThe table\
      \ next to the first bar chart disaggregates the bar chart's data by shipment\
      \ id so that problematic shipments that are not offloading many devices may\
      \ be located and addressed. \n\nThe second bar chart tracks total devices assigned\
      \ to containers, grouped by the container's creation month and year. The blue\
      \ bar shows the total number of devices assigned to containers created in the\
      \ indicated month, and the yellow bar shows the total number of associated devices\
      \ offloading after the container's creation date.\n\nThe table next to the second\
      \ bar chart disaggregates the bar chart's data by container id so that problematic\
      \ containers that are not offloading many devices may be located and addressed. "
    row: 27
    col: 0
    width: 24
    height: 5
  - name: 'Section 1: Count Data'
    type: text
    title_text: 'Section 1: Count Data'
    body_text: 'This section tracks count data associated with GAVI & the Department
      of State grant programs, including total shipment and storage temperature points=,,
      total shipments, and total assets, all filterable by the country and associated
      grant. '
    row: 0
    col: 0
    width: 24
    height: 3
  - name: 'Section 3: Excursion Data'
    type: text
    title_text: 'Section 3: Excursion Data'
    body_text: "This section tracks the total number of excursions, warnings, and\
      \ alarms experienced by the chosen Country/Grant combo.\n\nThe shipments graph\
      \ is further customizable by origin and destination (if desired), arrival month\
      \ time frame, and excursion type. \n\nThe containers excursions graph is also\
      \ customizable by excursion start date and excursion type, as well as storage\
      \ group names and types. \n\nMost storage assets monitored by these grants exist\
      \ in a tiered system. For example, assets may be grouped into facilities (referred\
      \ to as group 1 here, indicating a first-level storage grouping), facilities\
      \ may be grouped into sub-districts (referred to as group 2 here, indicating\
      \ a collection of group 1 storage), and sub-distrcts may be grouped into regions\
      \ (referred to as group 3 here, indicating a collection of group 2 storage).\
      \ This structure varies depending on the country in question. You may choose\
      \ group types or specific group names under the \"More\" filter to see more\
      \ detailed data, or you may leave those filters blank, depending on your use\
      \ case. "
    row: 59
    col: 0
    width: 24
    height: 6
  - title: 'Time in 2-8C Temp Range: Shipments'
    name: 'Time in 2-8C Temp Range: Shipments'
    model: parsyl
    explore: gavi_dos_devices
    type: looker_donut_multiples
    fields: [gavi_dos_shipment_2_8_time.date_month, gavi_dos_shipment_2_8_time.temp_range,
      gavi_dos_shipment_2_8_time.days_in_range]
    pivots: [gavi_dos_shipment_2_8_time.temp_range]
    fill_fields: [gavi_dos_shipment_2_8_time.date_month]
    filters:
      gavi_dos_shipment_2_8_time.country_grant: ''
    sorts: [gavi_dos_shipment_2_8_time.date_month desc, gavi_dos_shipment_2_8_time.temp_range]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: gavi_dos_shipment_2_8_time.shipment_id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: count_distinct}]
    show_value_labels: false
    font_size: 12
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
    point_style: none
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    defaults_version: 1
    series_types: {}
    value_labels: legend
    label_type: labPer
    show_null_points: true
    interpolation: linear
    note_state: collapsed
    note_display: above
    note_text: |-
      This graph will update when you make selections on the following filters:
      *Country Grant
      *Origin
      *Destination
    listen:
      Origin: shipment.origin
      Destination: shipment.destination
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Shipment Arrival Date: shipment.end_date_date
      Shipment 2-8 Time-Month Selection: gavi_dos_shipment_2_8_time.date_month
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 110
    col: 0
    width: 24
    height: 10
  - title: Shipment Count
    name: Shipment Count
    model: parsyl
    explore: gavi_dos_devices
    type: single_value
    fields: [count_of_id, gavi_dos_devices.country_grant]
    sorts: [count_of_id desc]
    limit: 500
    dynamic_fields: [{measure: count_of_shipment_id, based_on: gavi_dos_shipment_2_8_time.shipment_id,
        expression: '', label: Count of Shipment ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}, {measure: count_of_id, based_on: shipment.id, expression: '',
        label: Count of ID, type: count_distinct, _kind_hint: measure, _type_hint: number},
      {category: table_calculation, expression: "sum(offset_list(${count_of_id},0,count(${gavi_dos_devices.country_grant})-row()+1))\n\
          \n", label: 'reverse running total shipment count ', value_format: !!null '',
        value_format_name: !!null '', _kind_hint: measure, table_calculation: reverse_running_total_shipment_count,
        _type_hint: number}]
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Total Shipments
    series_types: {}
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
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
    defaults_version: 1
    value_labels: legend
    label_type: labPer
    hidden_fields: [count_of_id]
    note_state: collapsed
    note_display: above
    note_text: 'This value will update when you select a new "Country Grant" value. '
    listen:
      Origin: shipment.origin
      Destination: shipment.destination
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Shipment Arrival Date: shipment.end_date_date
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 3
    col: 0
    width: 12
    height: 6
  - title: Shipment Temperature Points
    name: Shipment Temperature Points
    model: parsyl
    explore: gavi_dos_devices
    type: single_value
    fields: [temp_points_count]
    filters:
      shipment.id: "-NULL"
      device_data.temperature: NOT NULL
    limit: 500
    dynamic_fields: [{measure: count_of_shipment_id, based_on: gavi_dos_shipment_2_8_time.shipment_id,
        expression: '', label: Count of Shipment ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}, {category: measure, expression: '', label: Temp Points
          Count, based_on: device_data.temperature, _kind_hint: measure, measure: temp_points_count,
        type: count_distinct, _type_hint: count_distinct}]
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Total Recorded Shipment Temperature Points
    series_types: {}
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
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
    defaults_version: 1
    value_labels: legend
    label_type: labPer
    note_state: collapsed
    note_display: above
    note_text: This value will update when you select a new "Country Grant" value.
    listen:
      Origin: shipment.origin
      Destination: shipment.destination
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Shipment Arrival Date: shipment.end_date_date
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 9
    col: 12
    width: 12
    height: 6
  - title: Total Storage Temperature Points
    name: Total Storage Temperature Points
    model: parsyl
    explore: gavi_dos_devices
    type: single_value
    fields: [temp_points_count]
    filters:
      container_data_status.container_id: "-NULL"
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Temp Points Count,
        based_on: device_data.temperature, _kind_hint: measure, measure: temp_points_count,
        type: count_distinct, _type_hint: count_distinct, id: 4ValGBzVae}]
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Total Storage Temperature Points
    series_types: {}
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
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
    defaults_version: 1
    value_labels: legend
    label_type: labPer
    note_state: collapsed
    note_display: above
    note_text: This value will update when you select a new "Country Grant" value.
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 15
    col: 12
    width: 12
    height: 6
  - title: 'Containers: Total Devices vs Devices Offloading'
    name: 'Containers: Total Devices vs Devices Offloading'
    model: parsyl
    explore: gavi_dos_devices
    type: looker_bar
    fields: [container_data_status.cnt_devs, container_data_status.offloaded_devices]
    filters: {}
    limit: 500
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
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
    y_axes: [{label: Device Count, orientation: bottom, series: [{axisId: container_data_status.cnt_devs,
            id: container_data_status.cnt_devs, name: Total Associated Devices}, {
            axisId: container_data_status.offloaded_devices, id: container_data_status.offloaded_devices,
            name: Total Devices Offloading}], showLabels: true, showValues: true,
        unpinAxis: false, tickDensity: default, tickDensityCustom: 5, type: linear}]
    series_types: {}
    show_null_points: true
    interpolation: linear
    defaults_version: 1
    note_state: collapsed
    note_display: above
    note_text: This tile will update when you select a new "Country Grant" value.
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 39
    col: 0
    width: 12
    height: 8
  - title: 'Containers: Total Devices vs Devices Offloading'
    name: 'Containers: Total Devices vs Devices Offloading (2)'
    model: parsyl
    explore: gavi_dos_devices
    type: looker_grid
    fields: [container_data_status.container_id, container_data_status.cnt_devs, container_data_status.offloaded_devices]
    filters:
      container_data_status.container_id: "-NULL"
    sorts: [container_data_status.cnt_devs desc]
    limit: 500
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
    header_font_size: 12
    rows_font_size: 12
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    series_types: {}
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    defaults_version: 1
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 39
    col: 12
    width: 12
    height: 8
  - title: 'Storage: Time in 2-8C Temp Range'
    name: 'Storage: Time in 2-8C Temp Range'
    model: parsyl
    explore: gavi_dos_devices
    type: looker_donut_multiples
    fields: [gavi_dos_storage_overall_2_8_time.temp_month, gavi_dos_storage_overall_2_8_time.days_in_range,
      gavi_dos_storage_overall_2_8_time.temp_range]
    pivots: [gavi_dos_storage_overall_2_8_time.temp_range]
    fill_fields: [gavi_dos_storage_overall_2_8_time.temp_month]
    filters:
      gavi_dos_storage_overall_2_8_time.temp_month: NOT NULL
    sorts: [gavi_dos_storage_overall_2_8_time.temp_month, gavi_dos_storage_overall_2_8_time.temp_range]
    limit: 500
    show_value_labels: false
    font_size: 12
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
    point_style: none
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    defaults_version: 1
    series_types: {}
    note_state: collapsed
    note_display: above
    note_text: "This graph will update when you make selections on the following filters:\
      \ \n* Country Grant\n*Group 3 Name and Type (under 'More' filters)\n*Group 2\
      \ Name and Type (under 'More' filters)\n*Group 1 Name and Type (under 'More'\
      \ filters)"
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 120
    col: 0
    width: 24
    height: 11
  - name: 'Section 4: Time in Temp Ranges'
    type: text
    title_text: 'Section 4: Time in Temp Ranges'
    body_text: "The pie charts below detail the share of time that shipments and storage\
      \ assets spent in the (typically desirable) 2-8C temperature range, above it,\
      \ and below it, on a monthly basis. You may click the icons in the legend to\
      \ toggle their display on and off. \n\nThe storage pie chart tile is highly\
      \ customizable--you may either choose no filters whatsoever to see the most\
      \ macro possible view of storage time in temperature ranges, or you may choose\
      \ a country/grant combination, and then under the \"More\" tab in the filters\
      \ header, you may choose storage group types and names if you need to, but it\
      \ is not required. "
    row: 103
    col: 0
    width: 24
    height: 7
  - title: Excursions per Device per Container
    name: Excursions per Device per Container
    model: parsyl
    explore: gavi_dos_devices
    type: looker_column
    fields: [avg_exc_per_dev_cnt.exc_per_dev, avg_exc_per_dev_cnt.severity, avg_exc_per_dev_cnt.exc_start_date_month,
      count_of_container_id]
    pivots: [avg_exc_per_dev_cnt.severity]
    fill_fields: [avg_exc_per_dev_cnt.exc_start_date_month]
    filters:
      avg_exc_per_dev_cnt.severity: NOT NULL
      avg_exc_per_dev_cnt.exc_start_date_date: 6 months
      count_of_container_id: NOT NULL
    sorts: [avg_exc_per_dev_cnt.severity, avg_exc_per_dev_cnt.exc_start_date_month
        desc]
    limit: 500
    dynamic_fields: [{category: table_calculation, expression: 'if(is_null(${avg_exc_per_dev_cnt.exc_per_dev}/${count_of_container_id}),0,${avg_exc_per_dev_cnt.exc_per_dev}/${count_of_container_id})',
        label: Excursions per Device per Container, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: excursions_per_device_per_container,
        _type_hint: number, id: DoHLZgwhfb}, {measure: count_of_container_id, based_on: container_place.container_id,
        expression: '', label: Count of Container ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number, id: EyHUdF9VOO}]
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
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
    show_null_points: true
    interpolation: linear
    x_axis_label: Excursion Start Date
    series_types: {}
    series_labels:
      0 - excursions_per_device_per_container: Excursion
      1 - excursions_per_device_per_container: Warning
      2 - excursions_per_device_per_container: Alarm
    hidden_fields: [avg_exc_per_dev_cnt.exc_per_dev, count_of_container_id]
    show_row_numbers: true
    transpose: false
    truncate_text: true
    hide_totals: false
    hide_row_totals: false
    size_to_fit: true
    table_theme: white
    enable_conditional_formatting: false
    header_text_alignment: left
    header_font_size: 12
    rows_font_size: 12
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    defaults_version: 1
    hidden_series: []
    value_labels: legend
    label_type: labPer
    map_plot_mode: points
    heatmap_gridlines: false
    heatmap_gridlines_empty: false
    heatmap_opacity: 0.5
    show_region_field: true
    draw_map_labels_above_data: true
    map_tile_provider: light
    map_position: fit_data
    map_scale_indicator: 'off'
    map_pannable: true
    map_zoomable: true
    map_marker_type: circle
    map_marker_icon_name: default
    map_marker_radius_mode: proportional_value
    map_marker_units: meters
    map_marker_proportional_scale_type: linear
    map_marker_color_mode: fixed
    show_legend: true
    quantize_map_value_colors: false
    reverse_map_value_colors: false
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    up_color: false
    down_color: false
    total_color: false
    groupBars: true
    labelSize: 10pt
    showLegend: true
    note_state: collapsed
    note_display: above
    note_text: "This graph will update when you make selections on the following filters:\
      \ \n* Country Grant\n*Excursion Start Date\n*Group 3 Name and Type (under 'More'\
      \ filters)\n*Group 2 Name and Type (under 'More' filters)\n*Group 1 Name and\
      \ Type (under 'More' filters)"
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Excursion Start Date: temperature_excursion.exc_start_date_date
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 73
    col: 0
    width: 24
    height: 10
  - title: Facility Count
    name: Facility Count
    model: parsyl
    explore: gavi_dos_devices
    type: single_value
    fields: [count_of_place1_id]
    filters: {}
    limit: 500
    dynamic_fields: [{measure: count_of_place1_id, based_on: container_place.place1_id,
        expression: '', label: Count of Place1 ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number, id: BbRWlrjesP}]
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Facility Count
    hidden_fields: []
    defaults_version: 1
    note_state: collapsed
    note_display: above
    note_text: "This value will update when you select a new \"Country Grant\" value.\n\
      \n"
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 15
    col: 0
    width: 12
    height: 6
  - title: Count of Shipments with Excursions
    name: Count of Shipments with Excursions
    model: parsyl
    explore: gavi_dos_devices
    type: single_value
    fields: [count_of_id]
    filters:
      temperature_excursion.exc_id: "-NULL"
    limit: 1000
    dynamic_fields: [{measure: count_of_id, based_on: shipment.id, expression: '',
        label: Count of ID, type: count_distinct, _kind_hint: measure, _type_hint: number},
      {category: table_calculation, expression: 'if(${temperature_excursion.exc_id}
          is null,1, 0)', label: count null excursion shipments, value_format: !!null '',
        value_format_name: !!null '', _kind_hint: dimension, table_calculation: count_null_excursion_shipments,
        _type_hint: !!null '', is_disabled: true}]
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Count of Shipments with Excursions
    show_view_names: false
    show_row_numbers: true
    transpose: false
    truncate_text: true
    hide_totals: false
    hide_row_totals: false
    size_to_fit: true
    table_theme: white
    limit_displayed_rows: false
    header_text_alignment: left
    header_font_size: 12
    rows_font_size: 12
    defaults_version: 1
    series_types: {}
    note_state: collapsed
    note_display: above
    note_text: This value will update when you select a new "Country Grant" value.
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 21
    col: 12
    width: 12
    height: 6
  - title: Storage Excursion Counts by Month
    name: Storage Excursion Counts by Month
    model: parsyl
    explore: gavi_dos_devices
    type: looker_column
    fields: [temperature_excursion.exc_start_date_month, temperature_excursion.count,
      temperature_excursion.severity]
    pivots: [temperature_excursion.severity]
    fill_fields: [temperature_excursion.exc_start_date_month]
    filters:
      container_place.container_type: coldbox,coldroom,freezer,refrigerator,refrigerator/freezer,standard
    sorts: [temperature_excursion.exc_start_date_month desc, temperature_excursion.severity]
    limit: 500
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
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
    hidden_series: []
    series_types: {}
    series_labels:
      0 - temperature_excursion.count: Excursion
      1 - temperature_excursion.count: Warning
      2 - temperature_excursion.count: Alarm
    show_null_points: true
    interpolation: linear
    defaults_version: 1
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Excursion Start Date: temperature_excursion.exc_start_date_date
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 83
    col: 0
    width: 24
    height: 6
  - title: Shipment Excursion Counts by Month
    name: Shipment Excursion Counts by Month
    model: parsyl
    explore: gavi_dos_devices
    type: looker_column
    fields: [temperature_excursion.exc_start_date_month, temperature_excursion.count,
      temperature_excursion.severity]
    pivots: [temperature_excursion.severity]
    fill_fields: [temperature_excursion.exc_start_date_month]
    filters:
      container_place.container_type: NULL,carrier,truck
    sorts: [temperature_excursion.exc_start_date_month desc, temperature_excursion.severity]
    limit: 500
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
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
    hidden_series: []
    series_types: {}
    series_labels:
      0 - temperature_excursion.count: Excursion
      1 - temperature_excursion.count: Warning
      2 - temperature_excursion.count: Alarm
    show_null_points: true
    interpolation: linear
    defaults_version: 1
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Shipment Arrival Date: shipment.end_date_date
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 89
    col: 0
    width: 24
    height: 6
  - title: Temperature Excursions by Origin/Destination by Time
    name: Temperature Excursions by Origin/Destination by Time
    model: parsyl
    explore: gavi_dos_devices
    type: looker_grid
    fields: [shipment.origin, shipment.destination, temperature_excursion.count, temperature_excursion.severity]
    pivots: [temperature_excursion.severity]
    filters:
      shipment.destination: "-NULL"
      shipment.origin: "-NULL"
    sorts: [temperature_excursion.severity, shipment.origin desc 0]
    limit: 500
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
    column_order: []
    show_totals: true
    show_row_totals: true
    truncate_header: false
    series_labels:
      temperature_excursion.count: Excursion Count
    series_cell_visualizations:
      temperature_excursion.count:
        is_active: true
    series_types: {}
    defaults_version: 1
    note_state: collapsed
    note_display: above
    note_text: 0 means excursion, 1 warning, 2 alarm
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Shipment Arrival Date: shipment.end_date_date
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 95
    col: 0
    width: 24
    height: 8
  - title: Total Shipments with Data by Origin/Destination
    name: Total Shipments with Data by Origin/Destination
    model: parsyl
    explore: gavi_dos_devices
    type: looker_grid
    fields: [shipment.origin, shipment.destination, count_of_shipment_id]
    filters:
      shipment.destination: "-NULL"
      shipment.origin: "-NULL"
      shipment_data_status_company_info_revised.offload_rate: ">0"
    sorts: [shipment.origin]
    limit: 500
    dynamic_fields: [{measure: count_of_shipment_id, based_on: shipment_data_status_company_info_revised.shipment_id,
        expression: '', label: Count of Shipment ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}]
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
      shipment_data_status_company_info.count: Total Shipments
    series_cell_visualizations:
      shipment_data_status_company_info.count:
        is_active: true
    x_axis_gridlines: false
    y_axis_gridlines: true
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
    stacking: ''
    legend_position: center
    point_style: none
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    show_null_points: true
    interpolation: linear
    defaults_version: 1
    series_types: {}
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Shipment Arrival Date: shipment.end_date_date
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 53
    col: 12
    width: 12
    height: 6
  - title: Total Shipments by Origin/Destination
    name: Total Shipments by Origin/Destination
    model: parsyl
    explore: gavi_dos_devices
    type: looker_grid
    fields: [shipment.origin, shipment.destination, shipment_count]
    filters:
      shipment.destination: "-NULL"
      shipment.origin: "-NULL"
    sorts: [shipment.origin]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number}]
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
      shipment_data_status_company_info.count: Total Shipments
    series_cell_visualizations:
      shipment_data_status_company_info.count:
        is_active: true
    x_axis_gridlines: false
    y_axis_gridlines: true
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
    stacking: ''
    legend_position: center
    point_style: none
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    show_null_points: true
    interpolation: linear
    defaults_version: 1
    series_types: {}
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Shipment Arrival Date: shipment.end_date_date
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 53
    col: 0
    width: 12
    height: 6
  - title: Total Shipments by Month
    name: Total Shipments by Month
    model: parsyl
    explore: gavi_dos_devices
    type: looker_column
    fields: [shipment.start_date_month, total_shipments]
    fill_fields: [shipment.start_date_month]
    filters:
      shipment.start_date_month: after 2022/04/01
    sorts: [shipment.start_date_month desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: !!null '', label: Total Shipments,
        value_format: !!null '', value_format_name: !!null '', based_on: shipment.id,
        _kind_hint: measure, measure: total_shipments, type: count_distinct, _type_hint: number}]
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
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
    show_row_numbers: true
    transpose: false
    truncate_text: true
    hide_totals: false
    hide_row_totals: false
    size_to_fit: true
    table_theme: white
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
      shipment_data_status_company_info.count: Total Shipments
    series_cell_visualizations:
      shipment_data_status_company_info.count:
        is_active: true
    show_null_points: true
    interpolation: linear
    defaults_version: 1
    series_types: {}
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Shipment Arrival Date: shipment.end_date_date
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 47
    col: 0
    width: 12
    height: 6
  - title: Total Shipments with Data by Month
    name: Total Shipments with Data by Month
    model: parsyl
    explore: gavi_dos_devices
    type: looker_grid
    fields: [total_shipments_with_data, shipment.start_date_month]
    fill_fields: [shipment.start_date_month]
    sorts: [shipment.start_date_month desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: !!null '', label: Total Shipments
          with Data, value_format: !!null '', value_format_name: !!null '', based_on: shipment_data_status_company_info_revised.shipment_id,
        _kind_hint: measure, measure: total_shipments_with_data, type: count_distinct,
        _type_hint: number}]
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
      shipment_data_status_company_info.count: Total Shipments
    series_cell_visualizations:
      shipment_data_status_company_info.count:
        is_active: true
    x_axis_gridlines: false
    y_axis_gridlines: true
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
    stacking: ''
    legend_position: center
    point_style: none
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    show_null_points: true
    interpolation: linear
    defaults_version: 1
    series_types: {}
    note_state: collapsed
    note_display: above
    note_text: If a month is missing, there were no shipments with data offloaded
      that month.
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Polarity: temperature_excursion.polarity
      Severity: temperature_excursion.severity
      Shipment Arrival Date: shipment.end_date_date
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 47
    col: 12
    width: 12
    height: 6
  - title: Avg Excursions Per Shipment-Device
    name: Avg Excursions Per Shipment-Device
    model: parsyl
    explore: gavi_dos_devices
    type: looker_column
    fields: [temperature_excursion.severity, temperature_excursion.exc_start_date_month,
      excursion_count, sum_of_shipment_devices_count, sum_of_no_data_devices_count]
    pivots: [temperature_excursion.severity]
    fill_fields: [temperature_excursion.exc_start_date_month]
    filters:
      temperature_excursion.exc_start_date_month: after 2018/01/01
    sorts: [temperature_excursion.exc_start_date_month desc, temperature_excursion.severity]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Excursion Count, based_on: temperature_excursion.exc_id,
        _kind_hint: measure, measure: excursion_count, type: count_distinct, _type_hint: number},
      {measure: sum_of_shipment_devices_count, based_on: shipment_data_status_company_info_revised.shipment_devices_count,
        expression: '', label: Sum of Shipment Devices Count, type: sum, _kind_hint: measure,
        _type_hint: number}, {measure: sum_of_no_data_devices_count, based_on: shipment_data_status_company_info_revised.no_data_devices_count,
        expression: '', label: Sum of No Data Devices Count, type: sum, _kind_hint: measure,
        _type_hint: number}, {category: table_calculation, expression: "${sum_of_shipment_devices_count}-${sum_of_no_data_devices_count}",
        label: Devices with Data Count, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: devices_with_data_count, _type_hint: number},
      {category: table_calculation, expression: "${excursion_count}/${sum_of_shipment_devices_count}",
        label: Excursions per Shipment-Device, value_format: !!null '', value_format_name: decimal_2,
        _kind_hint: measure, table_calculation: excursions_per_shipment_device, _type_hint: number}]
    query_timezone: America/Denver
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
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
    x_axis_label: Excursion Start Month
    series_types: {}
    series_labels:
      0 - excursions_per_shipment_device: Excursion
      1 - excursions_per_shipment_device: Warning
      2 - excursions_per_shipment_device: Alarm
    hidden_fields: [sum_of_shipment_devices_count, sum_of_no_data_devices_count, excursion_count,
      devices_with_data_count]
    show_null_points: true
    interpolation: linear
    defaults_version: 1
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 65
    col: 0
    width: 24
    height: 8
  - title: Revised Shipment Devices + Offloaded Devices Table
    name: Revised Shipment Devices + Offloaded Devices Table
    model: parsyl
    explore: gavi_dos_devices
    type: looker_grid
    fields: [shipment_data_status_company_info_revised.shipment_id, shipment_data_status_company_info_revised.shipment_devices_count_dim,
      shipment_data_status_company_info_revised.no_data_devices_count_dim]
    filters:
      shipment.end_date_date: 2022/04/01 to 2022/06/30
    sorts: [offloaded_devices_1]
    limit: 500
    column_limit: 50
    dynamic_fields: [{category: dimension, expression: "(${shipment_data_status_company_info_revised.shipment_devices_count_dim}-${shipment_data_status_company_info_revised.no_data_devices_count_dim})",
        label: Offloaded Devices, value_format: !!null '', value_format_name: !!null '',
        dimension: offloaded_devices, _kind_hint: dimension, _type_hint: number},
      {category: table_calculation, expression: "(${shipment_data_status_company_info_revised.shipment_devices_count_dim}-${shipment_data_status_company_info_revised.no_data_devices_count_dim})",
        label: Offloaded Devices, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: dimension, table_calculation: offloaded_devices_1, _type_hint: number}]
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
    header_font_size: 12
    rows_font_size: 12
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    defaults_version: 1
    note_state: collapsed
    note_display: above
    note_text: This tile will update when you select a new "Country Grant" and/or
      a new "Origin/Destination" value pair.
    hidden_fields: [shipment_data_status_company_info_revised.no_data_devices_count_dim]
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 32
    col: 12
    width: 12
    height: 7
  - title: Shipment Device Count vs Devices Offloading
    name: Shipment Device Count vs Devices Offloading
    model: parsyl
    explore: gavi_dos_devices
    type: looker_bar
    fields: [shipment_data_status_company_info_revised.shipment_devices_count, shipment_data_status_company_info_revised.no_data_devices_count]
    filters:
      shipment.end_date_date: 2022/04/01 to 2022/06/30
    sorts: [shipment_data_status_company_info.ship_end_month]
    limit: 500
    column_limit: 50
    dynamic_fields: [{category: measure, expression: !!null '', label: Total Shipment
          Devices, value_format: !!null '', value_format_name: !!null '', based_on: shipment_data_status_company_info_revised.shipment_devices_count,
        _kind_hint: measure, measure: total_shipment_devices, type: sum, _type_hint: number},
      {category: measure, expression: !!null '', label: Total Non-offloading Devices,
        value_format: !!null '', value_format_name: !!null '', based_on: shipment_data_status_company_info_revised.no_data_devices_count,
        _kind_hint: measure, measure: total_non_offloading_devices, type: sum, _type_hint: number},
      {category: table_calculation, expression: "${total_shipment_devices}-${total_non_offloading_devices}",
        label: Total Offloaded Devices, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: total_offloaded_devices, _type_hint: number,
        is_disabled: true}, {category: table_calculation, expression: "${shipment_data_status_company_info_revised.shipment_devices_count}-${shipment_data_status_company_info_revised.no_data_devices_count}",
        label: Offloaded Devices, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: offloaded_devices, _type_hint: number}]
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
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
    y_axes: [{label: Device Count, orientation: bottom, series: [{axisId: shipment_data_status_company_info.ship_devs,
            id: shipment_data_status_company_info.ship_devs, name: Total Shipment
              Devices}, {axisId: shipment_data_status_company_info.offloaded_devices,
            id: shipment_data_status_company_info.offloaded_devices, name: Total Offloaded
              Devices}], showLabels: true, showValues: true, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
    x_axis_label: Shipment Arrival Month-Year
    series_types: {}
    show_row_numbers: true
    transpose: false
    truncate_text: true
    hide_totals: false
    hide_row_totals: false
    size_to_fit: true
    table_theme: white
    enable_conditional_formatting: false
    header_text_alignment: left
    header_font_size: 12
    rows_font_size: 12
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    defaults_version: 1
    hidden_fields: [shipment_data_status_company_info_revised.no_data_devices_count]
    note_state: collapsed
    note_display: above
    note_text: This tile will update when you select a new "Country Grant" and/or
      a new "Origin/Destination" value pair.
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 32
    col: 0
    width: 12
    height: 7
  - title: Time In & Out of 2-8C Range by Storage Asset Type
    name: Time In & Out of 2-8C Range by Storage Asset Type
    model: parsyl
    explore: gavi_dos_devices
    type: looker_donut_multiples
    fields: [gavi_dos_storage_overall_2_8_time.days_in_range, gavi_dos_storage_overall_2_8_time.container_type,
      gavi_dos_storage_overall_2_8_time.temp_range]
    pivots: [gavi_dos_storage_overall_2_8_time.temp_range]
    filters:
      gavi_dos_storage_overall_2_8_time.temp_month: NOT NULL
      gavi_dos_storage_overall_2_8_time.container_type: "-NULL"
    sorts: [gavi_dos_storage_overall_2_8_time.container_type, gavi_dos_storage_overall_2_8_time.temp_range]
    limit: 500
    show_value_labels: false
    font_size: 12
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
    point_style: none
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    defaults_version: 1
    series_types: {}
    note_state: collapsed
    note_display: above
    note_text: "This graph will update when you make selections on the following filters:\
      \ \n* Country Grant\n*Group 3 Name and Type (under 'More' filters)\n*Group 2\
      \ Name and Type (under 'More' filters)\n*Group 1 Name and Type (under 'More'\
      \ filters)"
    value_labels: legend
    label_type: labPer
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Shipment 2-8 Time-Month Selection: gavi_dos_shipment_2_8_time.date_month
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 131
    col: 0
    width: 24
    height: 12
  - title: Storage Asset Counts
    name: Storage Asset Counts
    model: parsyl
    explore: gavi_dos_devices
    type: looker_grid
    fields: [gavi_dos_storage_overall_2_8_time.container_type, storage_asset_count]
    filters:
      gavi_dos_storage_overall_2_8_time.temp_month: NOT NULL
      gavi_dos_storage_overall_2_8_time.container_type: "-NULL"
    sorts: [storage_asset_count desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Storage Asset Count,
        based_on: gavi_dos_storage_overall_2_8_time.container_id, _kind_hint: measure,
        measure: storage_asset_count, type: count_distinct, _type_hint: number}]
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
    header_font_size: 12
    rows_font_size: 12
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    show_value_labels: false
    font_size: 12
    x_axis_gridlines: false
    y_axis_gridlines: true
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
    stacking: ''
    legend_position: center
    point_style: none
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    defaults_version: 1
    series_types: {}
    note_state: collapsed
    note_display: above
    note_text: "This graph will update when you make selections on the following filters:\
      \ \n* Country Grant\n*Group 3 Name and Type (under 'More' filters)\n*Group 2\
      \ Name and Type (under 'More' filters)\n*Group 1 Name and Type (under 'More'\
      \ filters)"
    value_labels: legend
    label_type: labPer
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 143
    col: 0
    width: 13
    height: 7
  - title: Time in & out of 2-8C Range--Shipments Overall
    name: Time in & out of 2-8C Range--Shipments Overall
    model: parsyl
    explore: gavi_dos_devices
    type: looker_pie
    fields: [gavi_dos_shipment_2_8_time.temp_range, gavi_dos_shipment_2_8_time.days_in_range]
    filters:
      gavi_dos_shipment_2_8_time.temp_range: "-NULL"
    sorts: [gavi_dos_shipment_2_8_time.temp_range]
    limit: 500
    query_timezone: America/Denver
    value_labels: legend
    label_type: labPer
    series_types: {}
    defaults_version: 1
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Shipment 2-8 Time-Month Selection: gavi_dos_shipment_2_8_time.date_month
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 150
    col: 0
    width: 13
    height: 9
  - title: Shipment Excursions
    name: Shipment Excursions
    model: parsyl
    explore: gavi_dos_devices
    type: single_value
    fields: [count_of_id, shipment.end_date_month]
    fill_fields: [shipment.end_date_month]
    filters:
      temperature_excursion.exc_id: "-NULL"
      shipment.end_date_month: 2 months
    sorts: [shipment.end_date_month desc]
    limit: 1000
    column_limit: 50
    dynamic_fields: [{measure: count_of_id, based_on: shipment.id, expression: '',
        label: Count of ID, type: count_distinct, _kind_hint: measure, _type_hint: number},
      {category: table_calculation, expression: 'if(${temperature_excursion.exc_id}
          is null,1, 0)', label: count null excursion shipments, value_format: !!null '',
        value_format_name: !!null '', _kind_hint: dimension, table_calculation: count_null_excursion_shipments,
        _type_hint: !!null '', is_disabled: true}]
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: true
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Shipment Excursions This Month
    comparison_label: Shipment Excursions Last Month
    show_view_names: false
    show_row_numbers: true
    transpose: false
    truncate_text: true
    hide_totals: false
    hide_row_totals: false
    size_to_fit: true
    table_theme: white
    limit_displayed_rows: false
    header_text_alignment: left
    header_font_size: 12
    rows_font_size: 12
    defaults_version: 1
    series_types: {}
    hidden_fields: [shipment.end_date_month]
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 3
    col: 12
    width: 12
    height: 6
  - title: Total Storage Assets (F)
    name: Total Storage Assets (F)
    model: parsyl
    explore: gavi_dos_devices
    type: single_value
    fields: [count_of_container_id]
    limit: 500
    dynamic_fields: [{measure: count_of_container_id, based_on: container_place.container_id,
        expression: '', label: Count of Container ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number, id: eufpNRScOL}]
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
    single_value_title: Total Storage Assets
    defaults_version: 1
    listen:
      Country Grant: gavi_dos_devices.country_grant
      Storage Asset Name: container_place.container_name
      Storage Asset Type: container_place.container_type
      Storage Asset Group 1 Name: container_place.place1_name
      Storage Asset Group 1 Type: container_place.place1_type
      Storage Group 2 Name: container_place.place2_name
      Storage Group 2 Type: container_place.place2_type
      Storage Group 3 Name: container_place.place3_name
      Storage Group 3 Type: container_place.place3_type
    row: 9
    col: 0
    width: 12
    height: 6
  filters:
  - name: Country Grant
    title: Country Grant
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: dropdown_menu
      display: inline
      options: []
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: gavi_dos_devices.country_grant
  - name: Origin
    title: Origin
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: popover
      options: []
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: shipment.origin
  - name: Destination
    title: Destination
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: popover
      options: []
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: shipment.destination
  - name: Excursion Start Date
    title: Excursion Start Date
    type: field_filter
    default_value: 2022/03/31 to 2022/06/30
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: temperature_excursion.exc_start_date_date
  - name: Exc Type
    title: Exc Type
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: dropdown_menu
      display: inline
      options: []
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: avg_exc_per_dev.exc_type
  - name: Shipment 2-8 Time-Month Selection
    title: Shipment 2-8 Time-Month Selection
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: gavi_dos_shipment_2_8_time.date_month
  - name: Shipment Arrival Date
    title: Shipment Arrival Date
    type: field_filter
    default_value: 2022/04/01 to 2022/05/02
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: shipment.end_date_date
  - name: Polarity
    title: Polarity
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: button_group
      display: inline
      options: []
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: temperature_excursion.polarity
  - name: Severity
    title: Severity
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: button_group
      display: inline
      options:
      - '0'
      - '1'
      - '2'
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: temperature_excursion.severity
  - name: Storage Asset Name
    title: Storage Asset Name
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: container_place.container_name
  - name: Storage Asset Type
    title: Storage Asset Type
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: container_place.container_type
  - name: Storage Asset Group 1 Name
    title: Storage Asset Group 1 Name
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: container_place.place1_name
  - name: Storage Asset Group 1 Type
    title: Storage Asset Group 1 Type
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: container_place.place1_type
  - name: Storage Group 2 Name
    title: Storage Group 2 Name
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: container_place.place2_name
  - name: Storage Group 2 Type
    title: Storage Group 2 Type
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: container_place.place2_type
  - name: Storage Group 3 Name
    title: Storage Group 3 Name
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: container_place.place3_name
  - name: Storage Group 3 Type
    title: Storage Group 3 Type
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: container_place.place3_type
