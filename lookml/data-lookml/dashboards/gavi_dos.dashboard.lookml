- dashboard: gavidos_reporting
  title: GAVI/DOS Reporting
  layout: newspaper
  preferred_viewer: dashboards-next
  description: ''
  elements:
  - name: Section 2b-Device Offload Tracking-by Shipment & Container, Monthly
    type: text
    title_text: Section 2b-Device Offload Tracking-by Shipment & Container, Monthly
    subtitle_text: ''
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
    row: 32
    col: 0
    width: 24
    height: 5
  - name: 'Section 2a: Device Offload Tracking-Countrywide'
    type: text
    title_text: 'Section 2a: Device Offload Tracking-Countrywide'
    subtitle_text: ''
    body_text: "This section tracks devices offloading data at the country and grant\
      \ level.\n\nThe first two tiles (Total Assigned Devices vs. Devices Offloading,\
      \ and Devices with No Offloads by Country/Grant) track devices offloading by\
      \ country and grant pair only. \n\nThe bar chart shows total assigned devices\
      \ and total devices that have successfully offloaded data at any given time.\
      \ The blue bar on the graph will stay constant over the length of the grant\
      \ period, and the yellow bar will grow in size. \n\nThe table next to the bar\
      \ chart lists device IDs and their associated country/grant pair that *have\
      \ not* offloaded any data successfully yet. This table is provided to facilitate\
      \ troubleshooting of specific devices. "
    row: 21
    col: 0
    width: 24
    height: 4
  - name: 'Section 1: Count Data'
    type: text
    title_text: 'Section 1: Count Data'
    subtitle_text: ''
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
    subtitle_text: ''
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
    row: 52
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
      Shipment Arrival Date: shipment.end_date_time
      Shipment 2-8 Time-Month Selection: gavi_dos_shipment_2_8_time.date_month
      Origin: shipment.origin
      Destination: shipment.destination
    row: 82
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
      gavi_dos_devices.country_grant: '"cote_dos"'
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
    row: 3
    col: 12
    width: 12
    height: 6
  - title: Total Storage Assets
    name: Total Storage Assets
    model: parsyl
    explore: gavi_dos_devices
    type: single_value
    fields: [container_count]
    filters:
      gavi_dos_devices.country_grant: '"cote_dos"'
    limit: 500
    dynamic_fields: [{measure: count_of_shipment_id, based_on: gavi_dos_shipment_2_8_time.shipment_id,
        expression: '', label: Count of Shipment ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}, {category: measure, expression: '', label: Temp Points
          Count, based_on: device_data.temperature, _kind_hint: measure, measure: temp_points_count,
        type: count_distinct, _type_hint: count_distinct}, {category: measure, expression: '',
        label: Container Count, based_on: container_group.container_id, _kind_hint: measure,
        measure: container_count, type: count_distinct, _type_hint: count_distinct}]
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
      Asset Name: container_group.container_name
      Asset Type: container_group.container_type
    row: 9
    col: 0
    width: 12
    height: 6
  - title: Total Storage Temperature Points
    name: Total Storage Temperature Points
    model: parsyl
    explore: gavi_dos_devices
    type: single_value
    fields: [temp_points_count]
    filters:
      gavi_dos_devices.country_grant: '"burkina_dos"'
      container_data_status.container_id: "-NULL"
    limit: 500
    dynamic_fields: [{measure: count_of_shipment_id, based_on: gavi_dos_shipment_2_8_time.shipment_id,
        expression: '', label: Count of Shipment ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}, {category: measure, expression: '', label: Temp Points
          Count, based_on: device_data.temperature, _kind_hint: measure, measure: temp_points_count,
        type: count_distinct, _type_hint: count_distinct}, {category: measure, expression: '',
        label: Container Count, based_on: container_group.container_id, _kind_hint: measure,
        measure: container_count, type: count_distinct, _type_hint: count_distinct}]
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
      Asset Name: container_group.container_name
      Asset Type: container_group.container_type
    row: 9
    col: 12
    width: 12
    height: 6
  - title: Total Devices vs Devices Offloading
    name: Total Devices vs Devices Offloading
    model: parsyl
    explore: gavi_dos_devices
    type: looker_bar
    fields: [total_assigned_devices, total_offloading_devices, gavi_dos_devices.country_grant]
    filters:
      gavi_dos_devices.country_grant: '"cote_dos"'
    sorts: [total_assigned_devices desc]
    limit: 500
    dynamic_fields: [{measure: count_of_shipment_id, based_on: gavi_dos_shipment_2_8_time.shipment_id,
        expression: '', label: Count of Shipment ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}, {category: measure, expression: '', label: Temp Points
          Count, based_on: device_data.temperature, _kind_hint: measure, measure: temp_points_count,
        type: count_distinct, _type_hint: count_distinct}, {category: measure, expression: '',
        label: Container Count, based_on: container_group.container_id, _kind_hint: measure,
        measure: container_count, type: count_distinct, _type_hint: count_distinct},
      {category: measure, expression: '', label: Total Assigned Devices, based_on: gavi_dos_devices.device_id,
        _kind_hint: measure, measure: total_assigned_devices, type: count_distinct,
        _type_hint: count_distinct}, {category: measure, expression: '', label: Total
          Offloading Devices, based_on: gavi_dos_successful_offloads.device_id, _kind_hint: measure,
        measure: total_offloading_devices, type: count_distinct, _type_hint: count_distinct}]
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
    custom_color_enabled: true
    show_single_value_title: true
    single_value_title: Total Storage Temperature Points
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    series_types: {}
    defaults_version: 1
    value_labels: legend
    label_type: labPer
    note_state: collapsed
    note_display: above
    note_text: This tile will update when you select a new "Country Grant" value.
    listen:
      Origin: shipment.origin
      Destination: shipment.destination
      Asset Name: container_group.container_name
      Asset Type: container_group.container_type
    row: 25
    col: 0
    width: 13
    height: 7
  - title: Devices with No Offloads
    name: Devices with No Offloads
    model: parsyl
    explore: gavi_dos_devices
    type: looker_grid
    fields: [gavi_dos_offload_issues.country_grant, gavi_dos_offload_issues.device_id]
    sorts: [gavi_dos_offload_issues.country_grant]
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
    defaults_version: 1
    note_state: collapsed
    note_display: above
    note_text: This tile will update when you select a new "Country Grant" value.
    listen:
      Origin: shipment.origin
      Destination: shipment.destination
      Asset Name: container_group.container_name
      Asset Type: container_group.container_type
    row: 25
    col: 13
    width: 9
    height: 7
  - title: Shipment Device Count vs Devices Offloading
    name: Shipment Device Count vs Devices Offloading
    model: parsyl
    explore: gavi_dos_devices
    type: looker_bar
    fields: [shipment_data_status_company_info.ship_devs, shipment_data_status_company_info.offloaded_devices,
      shipment_data_status_company_info.ship_end_month]
    fill_fields: [shipment_data_status_company_info.ship_end_month]
    filters:
      gavi_dos_devices.country_grant: '"cote_dos"'
      shipment_data_status_company_info.shipment_id: "-NULL"
    sorts: [shipment_data_status_company_info.ship_end_month]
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
    hidden_fields: []
    note_state: collapsed
    note_display: above
    note_text: This tile will update when you select a new "Country Grant" and/or
      a new "Origin/Destination" value pair.
    listen:
      Origin: shipment.origin
      Destination: shipment.destination
    row: 37
    col: 0
    width: 12
    height: 7
  - title: Shipment Device Count vs Devices Offloading
    name: Shipment Device Count vs Devices Offloading (2)
    model: parsyl
    explore: gavi_dos_devices
    type: looker_grid
    fields: [shipment_data_status_company_info.shipment_id, shipment_data_status_company_info.offloaded_devices,
      shipment_data_status_company_info.ship_devs]
    filters:
      gavi_dos_devices.country_grant: '"cote_dos"'
      shipment_data_status_company_info.shipment_id: "-NULL"
    sorts: [shipment_data_status_company_info.offloaded_devices desc]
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
    defaults_version: 1
    note_state: collapsed
    note_display: above
    note_text: This tile will update when you select a new "Country Grant" and/or
      a new "Origin/Destination" value pair.
    listen:
      Origin: shipment.origin
      Destination: shipment.destination
    row: 37
    col: 12
    width: 12
    height: 7
  - title: 'Containers: Total Devices vs Devices Offloading'
    name: 'Containers: Total Devices vs Devices Offloading'
    model: parsyl
    explore: gavi_dos_devices
    type: looker_bar
    fields: [container_data_status.cnt_devs, container_data_status.offloaded_devices]
    filters:
      gavi_dos_devices.country_grant: '"cote_dos"'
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
            id: container_data_status.cnt_devs, name: Total Associated Devices},
          {axisId: container_data_status.offloaded_devices, id: container_data_status.offloaded_devices,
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
      Asset Name: container_group.container_name
      Asset Type: container_group.container_type
    row: 44
    col: 0
    width: 12
    height: 8
  - title: 'Containers: Total Devices vs Devices Offloading'
    name: 'Containers: Total Devices vs Devices Offloading (2)'
    model: parsyl
    explore: gavi_dos_devices
    type: looker_grid
    fields: [container_data_status.container_id, container_data_status.cnt_devs,
      container_data_status.offloaded_devices]
    filters:
      gavi_dos_devices.country_grant: '"cote_dos"'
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
      Asset Name: container_group.container_name
      Asset Type: container_group.container_type
    row: 44
    col: 12
    width: 11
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
      gavi_dos_devices.country_grant: '"cote_dos"'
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
      Group 3 Type: container_group.group3_type
      Group 3 Name: container_group.group3_name
      Group 2 Type: container_group.group2_type
      Group 2 Name: container_group.group2_name
      Group 1 Type: container_group.group1_type
      Group 1 Name: container_group.group1_name
      Asset Name: container_group.container_name
      Asset Type: container_group.container_type
    row: 92
    col: 0
    width: 24
    height: 11
  - name: 'Section 4: Time in Temp Ranges'
    type: text
    title_text: 'Section 4: Time in Temp Ranges'
    subtitle_text: ''
    body_text: "The pie charts below detail the share of time that shipments and storage\
      \ assets spent in the (typically desirable) 2-8C temperature range, above it,\
      \ and below it, on a monthly basis. You may click the icons in the legend to\
      \ toggle their display on and off. \n\nThe storage pie chart tile is highly\
      \ customizable--you may either choose no filters whatsoever to see the most\
      \ macro possible view of storage time in temperature ranges, or you may choose\
      \ a country/grant combination, and then under the \"More\" tab in the filters\
      \ header, you may choose storage group types and names if you need to, but it\
      \ is not required. "
    row: 75
    col: 0
    width: 24
    height: 7
  - title: Avg Excursions Per Device Per Shipment
    name: Avg Excursions Per Device Per Shipment
    model: parsyl
    explore: gavi_dos_devices
    type: looker_line
    fields: [avg_exc_per_dev.ship_end_date_time, avg_exc_per_dev.exc_per_dev, shipment_count,
      avg_exc_per_dev.severity]
    pivots: [avg_exc_per_dev.severity]
    filters:
      shipment_count: ">=1"
      gavi_dos_devices.country_grant: '"cote_dos"'
      avg_exc_per_dev.severity: NOT NULL
    sorts: [avg_exc_per_dev.ship_end_date_time desc, avg_exc_per_dev.severity]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: avg_exc_per_dev.shipment_id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: 'if(is_null(${avg_exc_per_dev.exc_per_dev}/${shipment_count}),0,${avg_exc_per_dev.exc_per_dev}/${shipment_count})

          ', label: Excursions per Device per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: excursions_per_device_per_shipment,
        _type_hint: number}]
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
    show_null_points: true
    interpolation: linear
    x_axis_label: Shipment Arrival Date
    series_types: {}
    series_labels:
      0 - excursions_per_device_per_shipment: Excursion
      1 - excursions_per_device_per_shipment: Warning
      2 - excursions_per_device_per_shipment: Alarm
    hidden_fields: [avg_exc_per_dev.exc_per_dev, shipment_count]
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
    note_state: collapsed
    note_display: above
    note_text: 'This graph will update when you select the following filters: * Country
      Grant * Origin * Destination * Arrival Date * Excursion Type'
    listen:
      Shipment Arrival Date: avg_exc_per_dev.ship_end_date_time
      Exc Type: avg_exc_per_dev.exc_type
      Origin: shipment.origin
      Destination: shipment.destination
    row: 58
    col: 0
    width: 24
    height: 7
  - title: Excursions per Device per Container
    name: Excursions per Device per Container
    model: parsyl
    explore: gavi_dos_devices
    type: looker_column
    fields: [avg_exc_per_dev_cnt.exc_start_date_date, avg_exc_per_dev_cnt.exc_per_dev,
      count_of_container_id, avg_exc_per_dev_cnt.severity]
    pivots: [avg_exc_per_dev_cnt.severity]
    filters:
      avg_exc_per_dev_cnt.severity: NOT NULL
      gavi_dos_devices.country_grant: '"senegal_dos"'
      avg_exc_per_dev_cnt.exc_start_date_date: 6 months
      count_of_container_id: NOT NULL
    sorts: [avg_exc_per_dev_cnt.exc_start_date_date desc, avg_exc_per_dev_cnt.severity]
    limit: 500
    dynamic_fields: [{category: table_calculation, expression: 'if(is_null(${avg_exc_per_dev_cnt.exc_per_dev}/${count_of_container_id}),0,${avg_exc_per_dev_cnt.exc_per_dev}/${count_of_container_id})',
        label: Excursions per Device per Container, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: excursions_per_device_per_container,
        _type_hint: number}, {measure: count_of_container_id, based_on: container_group.container_id,
        expression: '', label: Count of Container ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}]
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
      Excursion Start Date (Storage Excursions Only): temperature_excursion.exc_start_date_date
      Group 3 Type: container_group.group3_type
      Group 3 Name: container_group.group3_name
      Group 2 Type: container_group.group2_type
      Group 2 Name: container_group.group2_name
      Group 1 Type: container_group.group1_type
      Group 1 Name: container_group.group1_name
      Asset Name: container_group.container_name
      Asset Type: container_group.container_type
    row: 65
    col: 0
    width: 24
    height: 10
  - title: Facility Count
    name: Facility Count
    model: parsyl
    explore: gavi_dos_devices
    type: single_value
    fields: [count_of_group1_id]
    filters:
      gavi_dos_devices.country_grant: '"cote_dos"'
      container_group.group1_type: facility
    sorts: [count_of_group1_id desc]
    limit: 500
    dynamic_fields: [{measure: count_of_group1_id, based_on: container_group.group1_id,
        expression: '', label: Count of Group1 ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}, {measure: count_of_group2_id, based_on: container_group.group2_id,
        expression: '', label: Count of Group2 ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}, {measure: count_of_group3_id, based_on: container_group.group3_id,
        expression: '', label: Count of Group3 ID, type: count_distinct, _kind_hint: measure,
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
    single_value_title: Facility Count
    hidden_fields: []
    defaults_version: 1
    note_state: collapsed
    note_display: above
    note_text: "This value will update when you select a new \"Country Grant\" value.\n\
      \n"
    listen: {}
    row: 15
    col: 0
    width: 12
    height: 6
  - title: Count of Shipments with No Excursions
    name: Count of Shipments with No Excursions
    model: parsyl
    explore: gavi_dos_devices
    type: single_value
    fields: [count_of_id]
    filters:
      shipment.id: "-NULL"
      temperature_excursion.exc_id: 'NULL'
    limit: 1000
    dynamic_fields: [{measure: count_of_id, based_on: shipment.id, expression: '',
        label: Count of ID, type: count_distinct, _kind_hint: measure, _type_hint: number},
      {category: table_calculation, expression: 'if(${temperature_excursion.exc_id} is null,1,
          0)', label: count null excursion shipments, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: dimension, table_calculation: count_null_excursion_shipments,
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
    single_value_title: Count of Shipments with No Excursions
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
    listen: {}
    row: 103
    col: 0
    width: 8
    height: 6
  - title: Avg Excursions per Device per Shipment
    name: Avg Excursions per Device per Shipment
    model: parsyl
    explore: device
    type: looker_line
    fields: [shipment.end_date_time, avg_exc_per_dev.exc_per_dev, shipment_count, avg_exc_per_dev.severity]
    pivots: [avg_exc_per_dev.severity]
    filters:
      company.name: Acme Smoked Fish
      avg_exc_per_dev.severity: NOT NULL
      shipment.end_date_time: 12 months
    sorts: [shipment.end_date_time desc, avg_exc_per_dev.severity]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: 'if(is_null(${avg_exc_per_dev.exc_per_dev}/${shipment_count}),0,${avg_exc_per_dev.exc_per_dev}/${shipment_count})

          ', label: Excursions per Device per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: excursions_per_device_per_shipment,
        _type_hint: number}]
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
    show_null_points: true
    interpolation: linear
    series_labels:
      0 - excursions_per_device_per_shipment: Excursion
      2 - excursions_per_device_per_shipment: Alarm
      1 - excursions_per_device_per_shipment: Warning
    defaults_version: 1
    hidden_fields: [avg_exc_per_dev.exc_per_dev, shipment_count]
    listen: {}
    row:
    col:
    width:
    height:
  filters:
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
  - name: Excursion Start Date (Storage Excursions Only)
    title: Excursion Start Date (Storage Excursions Only)
    type: field_filter
    default_value: 6 month
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: inline
      options: []
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: []
    field: temperature_excursion.exc_start_date_date
  - name: Shipment Arrival Date
    title: Shipment Arrival Date
    type: field_filter
    default_value: 6 month,not null
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: device
    listens_to_filters: []
    field: shipment.end_date_time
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
    default_value: 6 month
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
  - name: Group 3 Type
    title: Group 3 Type
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: button_group
      display: overflow
      options: []
    model: parsyl
    explore: device
    listens_to_filters: []
    field: container_group.group3_type
  - name: Group 3 Name
    title: Group 3 Name
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: overflow
      options: []
    model: parsyl
    explore: device
    listens_to_filters: [Group 3 Type]
    field: container_group.group3_name
  - name: Group 2 Type
    title: Group 2 Type
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: overflow
      options: []
    model: parsyl
    explore: device
    listens_to_filters: [Group 3 Type, Group 3 Name, Group 2 Name]
    field: container_group.group2_type
  - name: Group 2 Name
    title: Group 2 Name
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: overflow
      options: []
    model: parsyl
    explore: device
    listens_to_filters: [Group 3 Type, Group 3 Name, Group 2 Type]
    field: container_group.group2_name
  - name: Group 1 Type
    title: Group 1 Type
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: overflow
      options:
      - city
      - district
      - facility
      - province
      - region
      - sub-district
    model: parsyl
    explore: device
    listens_to_filters: [Group 1 Name, Group 3 Type, Group 3 Name, Group 2 Type, Group
        2 Name]
    field: container_group.group1_type
  - name: Group 1 Name
    title: Group 1 Name
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: overflow
      options: []
    model: parsyl
    explore: device
    listens_to_filters: [Group 3 Type, Group 3 Name, Group 2 Type, Group 2 Name, Group
        1 Type]
    field: container_group.group1_name
  - name: Asset Name
    title: Asset Name
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: overflow
      options: []
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: [Group 1 Name, Group 3 Type, Group 3 Name, Group 2 Type, Group
        2 Name, Group 1 Type]
    field: container_group.container_name
  - name: Asset Type
    title: Asset Type
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: dropdown_menu
      display: overflow
      options: []
    model: parsyl
    explore: gavi_dos_devices
    listens_to_filters: [Group 3 Type, Group 3 Name, Group 2 Type, Group 2 Name, Group
        1 Type, Asset Name]
    field: container_group.container_type
