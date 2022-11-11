- dashboard: quarterly_business_review
  title: Quarterly Business Review
  layout: newspaper
  preferred_viewer: dashboards-next
  description: ''
  preferred_slug: Us2IPiuegTDLZOKgykpfd6
  elements:
  - title: Avg Shipment Duration (QA)
    name: Avg Shipment Duration (QA)
    model: parsyl
    explore: insurance
    type: single_value
    fields: [average_of_hours_shipment_duration]
    limit: 500
    dynamic_fields: [{measure: average_of_days_shipment_duration, based_on: insurance.days_shipment_duration,
        expression: '', label: Average of Days Shipment Duration, type: average, _kind_hint: measure,
        _type_hint: number}, {measure: average_of_hours_shipment_duration, based_on: insurance.hours_shipment_duration,
        expression: '', label: Average of Hours Shipment Duration, type: average,
        _kind_hint: measure, _type_hint: number}, {category: table_calculation, expression: "${average_of_hours_shipment_duration}/24",
        label: Average Shipment Duration (days), value_format: !!null '', value_format_name: decimal_2,
        _kind_hint: measure, table_calculation: average_shipment_duration_days, _type_hint: number}]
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
    single_value_title: Avg Shipment Duration (days)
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
    hidden_fields: [average_of_hours_shipment_duration]
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 13
    col: 0
    width: 8
    height: 6
  - title: Shipment Count
    name: Shipment Count
    model: parsyl
    explore: insurance
    type: single_value
    fields: [shipment_count]
    limit: 500
    dynamic_fields: [{measure: average_of_days_shipment_duration, based_on: insurance.days_shipment_duration,
        expression: '', label: Average of Days Shipment Duration, type: average, _kind_hint: measure,
        _type_hint: number}, {category: measure, expression: '', label: Shipment Count,
        based_on: insurance.id, _kind_hint: measure, measure: shipment_count, type: count_distinct,
        _type_hint: number}]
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
    single_value_title: Shipment Count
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
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 13
    col: 8
    width: 8
    height: 6
  - name: "% of Shipments with At Least One Alarm"
    title: "% of Shipments with At Least One Alarm"
    merged_queries:
    - model: parsyl
      explore: insurance
      type: table
      fields: [shipment_count, insurance.end_date_month]
      fill_fields: [insurance.end_date_month]
      filters:
        insurance.end_date_month: 2 months
      sorts: [insurance.end_date_month desc]
      limit: 500
      dynamic_fields: [{measure: average_of_days_shipment_duration, based_on: insurance.days_shipment_duration,
          expression: '', label: Average of Days Shipment Duration, type: average,
          _kind_hint: measure, _type_hint: number}, {category: measure, expression: '',
          label: Shipment Count, based_on: insurance.id, _kind_hint: measure, measure: shipment_count,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
    - model: parsyl
      explore: insurance
      type: table
      fields: [shipment_count_with_an_alarm, insurance.end_date_month]
      fill_fields: [insurance.end_date_month]
      filters:
        insurance.end_date_month: 2 months
        temp_excursion_insurance.severity: '2'
      sorts: [shipment_count_with_an_alarm desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (with
            an alarm), based_on: insurance.id, _kind_hint: measure, measure: shipment_count_with_an_alarm,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: insurance.end_date_month
        source_field_name: insurance.end_date_month
    custom_color_enabled: true
    show_single_value_title: true
    single_value_title: "% Shipments with an Alarm This Month"
    show_comparison: true
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    comparison_label: "% Shipments with an Alarm Last Month"
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    type: single_value
    hidden_fields: [shipment_count, shipment_count_with_an_alarm, insurance.end_date_month]
    series_types: {}
    dynamic_fields: [{category: table_calculation, expression: "${shipment_count_with_an_alarm}/${shipment_count}",
        label: "% Shipments with At Least One Alarm", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: shipments_with_at_least_one_alarm,
        _type_hint: number}]
    listen:
    - Route: insurance.route
      Shipment Origin: insurance.origin
      Company Name: stakeholder_mapping.company_name
    - Route: insurance.route
      Shipment Origin: insurance.origin
      Company Name: stakeholder_mapping.company_name
    row: 13
    col: 16
    width: 8
    height: 6
  - title: "% In-Spec vs Out of Spec Time"
    name: "% In-Spec vs Out of Spec Time"
    model: parsyl
    explore: insurance
    type: looker_donut_multiples
    fields: [company.name, shipment_duration_minutes, excursion_duration_minutes,
      device_count]
    filters:
      insurance.end_date_date: NOT NULL
      temp_excursion_insurance.severity: 0,NOT NULL,NOT NULL
    sorts: [out_of_spec_time desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: 'Shipment Duration
          (minutes) ', based_on: insurance.minutes_shipment_duration, _kind_hint: measure,
        measure: shipment_duration_minutes, type: sum, _type_hint: number}, {category: measure,
        expression: '', label: Excursion Duration (minutes), based_on: temp_excursion_insurance.minutes_excursion_duration,
        _kind_hint: measure, measure: excursion_duration_minutes, type: sum, _type_hint: number},
      {category: measure, expression: '', label: Device Count, based_on: shipment_device.device_id,
        _kind_hint: measure, measure: device_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: "${excursion_duration_minutes}/${device_count}",
        label: Excursion Duration per Device (minutes), value_format: !!null '', value_format_name: decimal_0,
        _kind_hint: measure, table_calculation: excursion_duration_per_device_minutes,
        _type_hint: number}, {category: table_calculation, expression: 'if((${excursion_duration_per_device_minutes}/${shipment_duration_minutes})>1,
          null, (${excursion_duration_per_device_minutes}/${shipment_duration_minutes}))',
        label: "% Out of Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: out_of_spec_time, _type_hint: number},
      {category: table_calculation, expression: "(1-${out_of_spec_time})", label: "%\
          \ In Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: in_spec_time, _type_hint: number}]
    query_timezone: America/Denver
    show_value_labels: true
    font_size: 12
    hidden_fields: [excursion_duration_minutes, device_count, shipment_duration_minutes,
      excursion_duration_per_device_minutes]
    series_types: {}
    defaults_version: 1
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 19
    col: 8
    width: 8
    height: 6
  - title: Alarms This Month
    name: Alarms This Month
    model: parsyl
    explore: insurance
    type: single_value
    fields: [alarm_count, temp_excursion_insurance.exc_start_date_month]
    fill_fields: [temp_excursion_insurance.exc_start_date_month]
    filters:
      temp_excursion_insurance.severity: '2'
      temp_excursion_insurance.exc_start_date_month: 2 months
    sorts: [temp_excursion_insurance.exc_start_date_month desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: 'Shipment Duration
          (minutes) ', based_on: insurance.minutes_shipment_duration, _kind_hint: measure,
        measure: shipment_duration_minutes, type: sum, _type_hint: number}, {category: measure,
        expression: '', label: Excursion Duration (minutes), based_on: temp_excursion_insurance.minutes_excursion_duration,
        _kind_hint: measure, measure: excursion_duration_minutes, type: sum, _type_hint: number},
      {category: measure, expression: '', label: Device Count, based_on: shipment_device.device_id,
        _kind_hint: measure, measure: device_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: "${excursion_duration_minutes}/${device_count}",
        label: Excursion Duration per Device (minutes), value_format: !!null '', value_format_name: decimal_0,
        _kind_hint: measure, table_calculation: excursion_duration_per_device_minutes,
        _type_hint: number, is_disabled: true}, {category: table_calculation, expression: 'if((${excursion_duration_per_device_minutes}/${shipment_duration_minutes})>1,
          null, (${excursion_duration_per_device_minutes}/${shipment_duration_minutes}))',
        label: "% Out of Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: out_of_spec_time, _type_hint: number,
        is_disabled: true}, {category: table_calculation, expression: "(1-${out_of_spec_time})",
        label: "% In Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: in_spec_time, _type_hint: number,
        is_disabled: true}, {category: measure, expression: '', label: Alarm Count,
        based_on: temp_excursion_insurance.exc_id, _kind_hint: measure, measure: alarm_count,
        type: count_distinct, _type_hint: number}]
    query_timezone: America/Denver
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: true
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Alarms this Month
    value_format: Alarms Last Month
    comparison_label: Alarms Last Month
    hidden_fields: [temp_excursion_insurance.exc_start_date_month]
    series_types: {}
    show_value_labels: true
    font_size: 12
    defaults_version: 1
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Company Name: stakeholder_mapping.company_name
    row: 19
    col: 0
    width: 8
    height: 6
  - title: Average Journey Time by Route (days)
    name: Average Journey Time by Route (days)
    model: parsyl
    explore: insurance
    type: looker_bar
    fields: [insurance.route, shipment_count, average_shipment_duration_hours]
    sorts: [average_shipment_duration_hours desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: insurance.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number},
      {category: measure, expression: '', label: Average Shipment Duration (hours),
        based_on: insurance.hours_shipment_duration, _kind_hint: measure, measure: average_shipment_duration_hours,
        type: average, _type_hint: number}, {category: table_calculation, expression: "${average_shipment_duration_hours}/24",
        label: Average Shipment Duration (days), value_format: !!null '', value_format_name: decimal_2,
        _kind_hint: measure, table_calculation: average_shipment_duration_days, _type_hint: number}]
    query_timezone: America/Denver
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: true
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
    color_application: undefined
    series_types: {}
    series_colors:
      average_shipment_duration_days: "#FED774"
    series_labels: {}
    hidden_fields: [average_shipment_duration_hours, shipment_count]
    hidden_points_if_no: []
    defaults_version: 1
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 30
    col: 0
    width: 24
    height: 21
  - title: Alarm Count & Shipment Count by Route
    name: Alarm Count & Shipment Count by Route
    model: parsyl
    explore: insurance
    type: looker_column
    fields: [insurance.route, shipment_count, alarm_count]
    filters:
      temp_excursion_insurance.severity: '2'
    sorts: [shipment_count desc 0]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Average Shipment Duration
          (day), based_on: insurance.days_shipment_duration, _kind_hint: measure,
        measure: average_shipment_duration_day, type: average, _type_hint: number},
      {category: measure, expression: '', label: Median Shipment Duration (days),
        based_on: insurance.days_shipment_duration, _kind_hint: measure, measure: median_shipment_duration_days,
        type: median, _type_hint: number}, {category: measure, expression: '', label: Shipment
          Count, based_on: insurance.id, _kind_hint: measure, measure: shipment_count,
        type: count_distinct, _type_hint: number}, {category: measure, expression: '',
        label: Alarm Count, based_on: temp_excursion_insurance.exc_id, _kind_hint: measure,
        measure: alarm_count, type: count_distinct, _type_hint: number}]
    query_timezone: America/Denver
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: true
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
    series_types:
      shipment_count: line
    series_labels: {}
    hidden_fields: []
    hidden_points_if_no: []
    defaults_version: 1
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 51
    col: 0
    width: 24
    height: 14
  - name: Alarm % by Route
    title: Alarm % by Route
    merged_queries:
    - model: parsyl
      explore: insurance
      type: looker_column
      fields: [insurance.route, shipment_count]
      sorts: [shipment_count desc 0]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Average Shipment
            Duration (day), based_on: insurance.days_shipment_duration, _kind_hint: measure,
          measure: average_shipment_duration_day, type: average, _type_hint: number},
        {category: measure, expression: '', label: Median Shipment Duration (days),
          based_on: insurance.days_shipment_duration, _kind_hint: measure, measure: median_shipment_duration_days,
          type: median, _type_hint: number}, {category: measure, expression: '', label: Shipment
            Count, based_on: insurance.id, _kind_hint: measure, measure: shipment_count,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      x_axis_gridlines: false
      y_axis_gridlines: true
      show_view_names: true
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
      series_types:
        shipment_count: line
      series_labels: {}
      hidden_fields: []
      hidden_points_if_no: []
      defaults_version: 1
    - model: parsyl
      explore: insurance
      type: table
      fields: [insurance.route, shipment_count_with_alarm]
      filters:
        temp_excursion_insurance.severity: '2'
      sorts: [shipment_count_with_alarm desc 0]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (with
            alarm), based_on: insurance.id, _kind_hint: measure, measure: shipment_count_with_alarm,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: insurance.route
        source_field_name: insurance.route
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
    series_colors:
      alarm_by_route: "#0C6189"
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    type: looker_column
    hidden_fields: [shipment_count, shipment_count_with_alarm]
    sorts: [alarm_by_route desc]
    dynamic_fields: [{category: table_calculation, expression: "${shipment_count_with_alarm}/${shipment_count}",
        label: Alarm % by Route, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: alarm_by_route, _type_hint: number}]
    listen:
    - Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    - Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 65
    col: 0
    width: 24
    height: 15
  - name: Alarm % by Origin
    title: Alarm % by Origin
    merged_queries:
    - model: parsyl
      explore: insurance
      type: looker_column
      fields: [shipment_count, insurance.origin]
      sorts: [shipment_count desc 0]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Average Shipment
            Duration (day), based_on: insurance.days_shipment_duration, _kind_hint: measure,
          measure: average_shipment_duration_day, type: average, _type_hint: number},
        {category: measure, expression: '', label: Median Shipment Duration (days),
          based_on: insurance.days_shipment_duration, _kind_hint: measure, measure: median_shipment_duration_days,
          type: median, _type_hint: number}, {category: measure, expression: '', label: Shipment
            Count, based_on: insurance.id, _kind_hint: measure, measure: shipment_count,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      x_axis_gridlines: false
      y_axis_gridlines: true
      show_view_names: true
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
      series_types:
        shipment_count: line
      series_labels: {}
      hidden_fields: []
      hidden_points_if_no: []
      defaults_version: 1
    - model: parsyl
      explore: insurance
      type: table
      fields: [shipment_count_with_alarm, insurance.origin]
      filters:
        temp_excursion_insurance.severity: '2'
      sorts: [shipment_count_with_alarm desc 0]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (with
            alarm), based_on: insurance.id, _kind_hint: measure, measure: shipment_count_with_alarm,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: insurance.origin
        source_field_name: insurance.origin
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
    series_colors:
      alarm_by_route: "#0C6189"
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    type: looker_column
    hidden_fields: [shipment_count, shipment_count_with_alarm]
    sorts: [alarm_by_origin desc]
    dynamic_fields: [{category: table_calculation, expression: "${shipment_count_with_alarm}/${shipment_count}",
        label: Alarm % by Origin, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: alarm_by_origin, _type_hint: number}]
    listen:
    - Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    - Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 161
    col: 0
    width: 24
    height: 11
  - name: Alarm % by Destination
    title: Alarm % by Destination
    merged_queries:
    - model: parsyl
      explore: insurance
      type: looker_column
      fields: [shipment_count, insurance.destination]
      sorts: [shipment_count desc 0]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Average Shipment
            Duration (day), based_on: insurance.days_shipment_duration, _kind_hint: measure,
          measure: average_shipment_duration_day, type: average, _type_hint: number},
        {category: measure, expression: '', label: Median Shipment Duration (days),
          based_on: insurance.days_shipment_duration, _kind_hint: measure, measure: median_shipment_duration_days,
          type: median, _type_hint: number}, {category: measure, expression: '', label: Shipment
            Count, based_on: insurance.id, _kind_hint: measure, measure: shipment_count,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      x_axis_gridlines: false
      y_axis_gridlines: true
      show_view_names: true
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
      series_types:
        shipment_count: line
      series_labels: {}
      hidden_fields: []
      hidden_points_if_no: []
      defaults_version: 1
    - model: parsyl
      explore: insurance
      type: table
      fields: [shipment_count_with_alarm, insurance.destination]
      filters:
        temp_excursion_insurance.severity: '2'
      sorts: [shipment_count_with_alarm desc 0]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (with
            alarm), based_on: insurance.id, _kind_hint: measure, measure: shipment_count_with_alarm,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: insurance.destination
        source_field_name: insurance.destination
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
    series_colors:
      alarm_by_route: "#0C6189"
      alarm_by_destination: "#013553"
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    type: looker_column
    hidden_fields: [shipment_count, shipment_count_with_alarm]
    sorts: [alarm_by_destination desc]
    dynamic_fields: [{category: table_calculation, expression: "${shipment_count_with_alarm}/${shipment_count}",
        label: Alarm % by Destination, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: alarm_by_destination, _type_hint: number}]
    listen:
    - Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    - Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 178
    col: 0
    width: 24
    height: 16
  - title: In-Spec vs Out-of-Spec Time by Route
    name: In-Spec vs Out-of-Spec Time by Route
    model: parsyl
    explore: insurance
    type: looker_column
    fields: [shipment_duration_minutes, excursion_duration_minutes, device_count,
      insurance.route, shipment_count]
    filters:
      temp_excursion_insurance.severity: 0,NULL
    sorts: [out_of_spec_time desc]
    limit: 500
    column_limit: 50
    dynamic_fields: [{category: measure, expression: '', label: 'Shipment Duration
          (minutes) ', based_on: insurance.minutes_shipment_duration, _kind_hint: measure,
        measure: shipment_duration_minutes, type: sum, _type_hint: number}, {category: measure,
        expression: '', label: Excursion Duration (minutes), based_on: temp_excursion_insurance.minutes_excursion_duration,
        _kind_hint: measure, measure: excursion_duration_minutes, type: sum, _type_hint: number},
      {category: measure, expression: '', label: Device Count, based_on: shipment_device.device_id,
        _kind_hint: measure, measure: device_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: "${excursion_duration_minutes}/${device_count}",
        label: Excursion Duration per Device (minutes), value_format: !!null '', value_format_name: decimal_0,
        _kind_hint: measure, table_calculation: excursion_duration_per_device_minutes,
        _type_hint: number}, {category: table_calculation, expression: 'if((${excursion_duration_per_device_minutes}/${shipment_duration_minutes})>1,
          null, (${excursion_duration_per_device_minutes}/${shipment_duration_minutes}))',
        label: "% Out of Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: out_of_spec_time, _type_hint: number},
      {category: table_calculation, expression: "(1-${out_of_spec_time})", label: "%\
          \ In Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: in_spec_time, _type_hint: number},
      {category: measure, expression: '', label: Shipment Count, based_on: insurance.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number}]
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
    show_value_labels: true
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    y_axes: [{label: "% Time In and Out of Spec", orientation: left, series: [{axisId: out_of_spec_time,
            id: out_of_spec_time, name: "% Out of Spec Time"}, {axisId: in_spec_time,
            id: in_spec_time, name: "% In Spec Time"}], showLabels: true, showValues: true,
        unpinAxis: false, tickDensity: default, tickDensityCustom: 5, type: linear},
      {label: !!null '', orientation: right, series: [{axisId: shipment_count, id: shipment_count,
            name: Shipment Count}], showLabels: true, showValues: true, unpinAxis: false,
        tickDensity: default, tickDensityCustom: 5, type: linear}]
    font_size: '12'
    series_types:
      shipment_count: line
    series_colors:
      out_of_spec_time: "#f0432f"
      in_spec_time: "#32ff3c"
    hidden_fields: [excursion_duration_minutes, device_count, shipment_duration_minutes,
      excursion_duration_per_device_minutes]
    defaults_version: 1
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 80
    col: 0
    width: 24
    height: 14
  - title: Overall Shipment Above/Below Spec Time
    name: Overall Shipment Above/Below Spec Time
    model: parsyl
    explore: insurance
    type: looker_pie
    fields: [temp_excursion_insurance.polarity, excursion_duration_minutes]
    fill_fields: [temp_excursion_insurance.polarity]
    filters:
      temp_excursion_insurance.severity: 0,NULL
    sorts: [excursion_duration_minutes desc 0]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Excursion Duration
          (minutes), based_on: temp_excursion_insurance.minutes_excursion_duration,
        _kind_hint: measure, measure: excursion_duration_minutes, type: sum, _type_hint: number},
      {category: table_calculation, expression: 'if(${temp_excursion_insurance.polarity}
          = yes, "above spec", "below spec")', label: Above/Below Spec, value_format: !!null '',
        value_format_name: !!null '', _kind_hint: dimension, table_calculation: abovebelow_spec,
        _type_hint: string}]
    query_timezone: America/Denver
    value_labels: legend
    label_type: labPer
    hidden_fields: [temp_excursion_insurance.polarity]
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
    series_types: {}
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 19
    col: 16
    width: 8
    height: 6
  - title: Above vs Below Spec Excursions by Route
    name: Above vs Below Spec Excursions by Route
    model: parsyl
    explore: insurance
    type: looker_donut_multiples
    fields: [excursion_duration_minutes, temp_excursion_insurance.polarity, insurance.route]
    pivots: [temp_excursion_insurance.polarity]
    fill_fields: [temp_excursion_insurance.polarity]
    filters:
      temp_excursion_insurance.severity: 0,NULL
    sorts: [temp_excursion_insurance.polarity, excursion_duration_minutes desc 0]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Excursion Duration
          (minutes), based_on: temp_excursion_insurance.minutes_excursion_duration,
        _kind_hint: measure, measure: excursion_duration_minutes, type: sum, _type_hint: number}]
    query_timezone: America/Denver
    show_value_labels: false
    font_size: 12
    charts_across: 2
    series_colors:
      No - excursion_duration_minutes: "#FED774"
      Yes - excursion_duration_minutes: "#26ADF0"
    series_labels:
      No - excursion_duration_minutes: below spec
      Yes - excursion_duration_minutes: above spec
    hidden_fields: []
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
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 94
    col: 0
    width: 24
    height: 19
  - title: Shipment Scoring by Route
    name: Shipment Scoring by Route
    model: parsyl
    explore: insurance
    type: looker_column
    fields: [insurance.route, shipment_scoring.main_severity, shipment_count]
    pivots: [shipment_scoring.main_severity]
    filters:
      shipment_scoring.main_severity: NOT NULL
    sorts: [shipment_scoring.main_severity, shipment_count desc 2]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Excursion Duration
          (minutes), based_on: temp_excursion_insurance.minutes_excursion_duration,
        _kind_hint: measure, measure: excursion_duration_minutes, type: sum, _type_hint: number},
      {category: measure, expression: '', label: Shipment Count, based_on: insurance.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number}]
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
    stacking: normal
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
    font_size: '12'
    series_types: {}
    series_colors:
      No - excursion_duration_minutes: "#FED774"
      Yes - excursion_duration_minutes: "#26ADF0"
      3 - shipment_count: "#ff644e"
      1 - shipment_count: "#4cf02f"
    series_labels:
      No - excursion_duration_minutes: below spec
      Yes - excursion_duration_minutes: above spec
      1 - shipment_count: Shipments with No or Minor Temp Abuse Detected
      2 - shipment_count: Shipments with Only Warnings Detected
      3 - shipment_count: Shipments with Only Alarms Detected
    charts_across: 2
    hidden_fields: []
    defaults_version: 1
    value_labels: legend
    label_type: labPer
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 122
    col: 0
    width: 24
    height: 22
  - title: Shipment Alarm Count & Shipment Count by Origin
    name: Shipment Alarm Count & Shipment Count by Origin
    model: parsyl
    explore: insurance
    type: looker_column
    fields: [shipment_count, alarm_count, insurance.origin]
    filters:
      temp_excursion_insurance.severity: '2'
    sorts: [shipment_count desc 0]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Average Shipment Duration
          (day), based_on: insurance.days_shipment_duration, _kind_hint: measure,
        measure: average_shipment_duration_day, type: average, _type_hint: number},
      {category: measure, expression: '', label: Median Shipment Duration (days),
        based_on: insurance.days_shipment_duration, _kind_hint: measure, measure: median_shipment_duration_days,
        type: median, _type_hint: number}, {category: measure, expression: '', label: Shipment
          Count, based_on: insurance.id, _kind_hint: measure, measure: shipment_count,
        type: count_distinct, _type_hint: number}, {category: measure, expression: '',
        label: Alarm Count, based_on: temp_excursion_insurance.exc_id, _kind_hint: measure,
        measure: alarm_count, type: count_distinct, _type_hint: number}]
    query_timezone: America/Denver
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: true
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
    series_types:
      shipment_count: line
    series_labels: {}
    hidden_fields: []
    hidden_points_if_no: []
    defaults_version: 1
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 150
    col: 0
    width: 24
    height: 11
  - title: Shipment Count and Alarm Count by Destination
    name: Shipment Count and Alarm Count by Destination
    model: parsyl
    explore: insurance
    type: looker_column
    fields: [shipment_count, alarm_count, insurance.destination]
    filters:
      temp_excursion_insurance.severity: '2'
    sorts: [shipment_count desc 0]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Average Shipment Duration
          (day), based_on: insurance.days_shipment_duration, _kind_hint: measure,
        measure: average_shipment_duration_day, type: average, _type_hint: number},
      {category: measure, expression: '', label: Median Shipment Duration (days),
        based_on: insurance.days_shipment_duration, _kind_hint: measure, measure: median_shipment_duration_days,
        type: median, _type_hint: number}, {category: measure, expression: '', label: Shipment
          Count, based_on: insurance.id, _kind_hint: measure, measure: shipment_count,
        type: count_distinct, _type_hint: number}, {category: measure, expression: '',
        label: Alarm Count, based_on: temp_excursion_insurance.exc_id, _kind_hint: measure,
        measure: alarm_count, type: count_distinct, _type_hint: number}]
    query_timezone: America/Denver
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: true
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
    series_types:
      shipment_count: line
    series_labels: {}
    hidden_fields: []
    hidden_points_if_no: []
    defaults_version: 1
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 194
    col: 0
    width: 24
    height: 14
  - title: Shipment Volume by Month
    name: Shipment Volume by Month
    model: parsyl
    explore: insurance
    type: looker_column
    fields: [shipment_count, insurance.end_date_month]
    fill_fields: [insurance.end_date_month]
    sorts: [shipment_count desc 0]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Average Shipment Duration
          (day), based_on: insurance.days_shipment_duration, _kind_hint: measure,
        measure: average_shipment_duration_day, type: average, _type_hint: number},
      {category: measure, expression: '', label: Median Shipment Duration (days),
        based_on: insurance.days_shipment_duration, _kind_hint: measure, measure: median_shipment_duration_days,
        type: median, _type_hint: number}, {category: measure, expression: '', label: Shipment
          Count, based_on: insurance.id, _kind_hint: measure, measure: shipment_count,
        type: count_distinct, _type_hint: number}, {category: measure, expression: '',
        label: Alarm Count, based_on: temp_excursion_insurance.exc_id, _kind_hint: measure,
        measure: alarm_count, type: count_distinct, _type_hint: number}]
    query_timezone: America/Denver
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: true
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
    series_types:
      shipment_count: line
    series_labels: {}
    hidden_fields: []
    hidden_points_if_no: []
    defaults_version: 1
    listen:
      Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 214
    col: 0
    width: 24
    height: 13
  - name: Alarm % by Arrival Month
    title: Alarm % by Arrival Month
    merged_queries:
    - model: parsyl
      explore: insurance
      type: looker_column
      fields: [shipment_count, insurance.end_date_month]
      fill_fields: [insurance.end_date_month]
      sorts: [shipment_count desc 0]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Average Shipment
            Duration (day), based_on: insurance.days_shipment_duration, _kind_hint: measure,
          measure: average_shipment_duration_day, type: average, _type_hint: number},
        {category: measure, expression: '', label: Median Shipment Duration (days),
          based_on: insurance.days_shipment_duration, _kind_hint: measure, measure: median_shipment_duration_days,
          type: median, _type_hint: number}, {category: measure, expression: '', label: Shipment
            Count, based_on: insurance.id, _kind_hint: measure, measure: shipment_count,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      x_axis_gridlines: false
      y_axis_gridlines: true
      show_view_names: true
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
      series_types:
        shipment_count: line
      series_labels: {}
      hidden_fields: []
      hidden_points_if_no: []
      defaults_version: 1
    - model: parsyl
      explore: insurance
      type: table
      fields: [shipment_count_with_alarm, insurance.end_date_month]
      fill_fields: [insurance.end_date_month]
      filters:
        temp_excursion_insurance.severity: '2'
      sorts: [shipment_count_with_alarm desc 0]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (with
            alarm), based_on: insurance.id, _kind_hint: measure, measure: shipment_count_with_alarm,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: insurance.end_date_month
        source_field_name: insurance.end_date_month
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: false
    show_y_axis_labels: true
    show_y_axis_ticks: true
    y_axis_tick_density: default
    y_axis_tick_density_custom: 5
    show_x_axis_label: true
    x_axis_label: Shipment Arrival Month
    show_x_axis_ticks: true
    y_axis_scale_mode: linear
    x_axis_reversed: false
    y_axis_reversed: false
    plot_size_by_field: false
    trellis: ''
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
    series_types: {}
    point_style: circle
    series_colors:
      alarm_by_route: "#0C6189"
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    show_null_points: true
    interpolation: linear
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    type: looker_line
    hidden_fields: [shipment_count, shipment_count_with_alarm]
    sorts: [insurance.end_date_month]
    dynamic_fields: [{category: table_calculation, expression: "${shipment_count_with_alarm}/${shipment_count}",
        label: Alarm % by Month, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: alarm_by_month, _type_hint: number}]
    listen:
    - Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    - Route: insurance.route
      Shipment Origin: insurance.origin
      Shipment Arrival Month: insurance.end_date_month
      Company Name: stakeholder_mapping.company_name
    row: 227
    col: 0
    width: 24
    height: 14
  - title: 'Storage: Total Time Outside of Thresholds (days)'
    name: 'Storage: Total Time Outside of Thresholds (days)'
    model: parsyl
    explore: container
    type: single_value
    fields: [sum_of_days_excursion_duration]
    limit: 500
    dynamic_fields: [{measure: sum_of_days_excursion_duration, based_on: temp_excursion_insurance.days_excursion_duration,
        expression: '', label: Sum of Days Excursion Duration, type: sum, _kind_hint: measure,
        _type_hint: number}]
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
    single_value_title: 'Storage: Total Time Outside of Thresholds (days)'
    defaults_version: 1
    listen:
      Storage Recorded Month: storage_scoring.recorded_month
      Company Name: company.name
    row: 245
    col: 0
    width: 12
    height: 9
  - title: 'Storage: Total Time Outside of Thresholds per Storage Asset (days)'
    name: 'Storage: Total Time Outside of Thresholds per Storage Asset (days)'
    model: parsyl
    explore: container
    type: single_value
    fields: [sum_of_days_excursion_duration, count_of_container_id]
    limit: 500
    dynamic_fields: [{measure: sum_of_days_excursion_duration, based_on: temp_excursion_insurance.days_excursion_duration,
        expression: '', label: Sum of Days Excursion Duration, type: sum, _kind_hint: measure,
        _type_hint: number}, {measure: count_of_container_id, based_on: container_place.container_id,
        expression: '', label: Count of Container ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}, {category: table_calculation, expression: "${sum_of_days_excursion_duration}/${count_of_container_id}",
        label: Time Outside of Thresholds per Storage Asset, value_format: !!null '',
        value_format_name: decimal_2, _kind_hint: measure, table_calculation: time_outside_of_thresholds_per_storage_asset,
        _type_hint: number}]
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
    single_value_title: 'Storage: Total Time Outside of Thresholds per Storage Asset
      (days)'
    defaults_version: 1
    hidden_fields: [sum_of_days_excursion_duration, count_of_container_id]
    listen:
      Storage Recorded Month: storage_scoring.recorded_month
      Company Name: company.name
    row: 245
    col: 12
    width: 12
    height: 9
  - title: Alarm Count-Storage
    name: Alarm Count-Storage
    model: parsyl
    explore: container
    type: single_value
    fields: [count_of_exc_id]
    filters:
      temp_excursion_insurance.severity: '2'
    limit: 500
    dynamic_fields: [{measure: sum_of_days_excursion_duration, based_on: temp_excursion_insurance.days_excursion_duration,
        expression: '', label: Sum of Days Excursion Duration, type: sum, _kind_hint: measure,
        _type_hint: number}, {measure: count_of_container_id, based_on: container_place.container_id,
        expression: '', label: Count of Container ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}, {category: table_calculation, expression: "${sum_of_days_excursion_duration}/${count_of_container_id}",
        label: Time Outside of Thresholds per Storage Asset, value_format: !!null '',
        value_format_name: decimal_2, _kind_hint: measure, table_calculation: time_outside_of_thresholds_per_storage_asset,
        _type_hint: number, is_disabled: true}, {measure: count_of_exc_id, based_on: temp_excursion_insurance.exc_id,
        expression: '', label: Count of Exc ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}, {category: table_calculation, expression: "${count_of_exc_id}",
        label: Alarm Count (Storage), value_format: !!null '', value_format_name: decimal_0,
        _kind_hint: measure, table_calculation: alarm_count_storage, _type_hint: number}]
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
    single_value_title: Alarm Count-Storage
    defaults_version: 1
    hidden_fields: [count_of_exc_id]
    listen:
      Storage Recorded Month: storage_scoring.recorded_month
      Company Name: company.name
    row: 254
    col: 0
    width: 12
    height: 10
  - title: 'Storage: Time Outside of Thresholds per Device (days)'
    name: 'Storage: Time Outside of Thresholds per Device (days)'
    model: parsyl
    explore: container
    type: single_value
    fields: [sum_of_days_excursion_duration, device_count]
    limit: 500
    column_limit: 50
    dynamic_fields: [{measure: sum_of_days_excursion_duration, based_on: temp_excursion_insurance.days_excursion_duration,
        expression: '', label: Sum of Days Excursion Duration, type: sum, _kind_hint: measure,
        _type_hint: number}, {category: measure, expression: '', label: Device Count,
        based_on: device.id, _kind_hint: measure, measure: device_count, type: count_distinct,
        _type_hint: number}, {category: table_calculation, expression: "${sum_of_days_excursion_duration}/${device_count}",
        label: 'Storage: Time Outside of Thresholds per Device (days)', value_format: !!null '',
        value_format_name: decimal_2, _kind_hint: measure, table_calculation: storage_time_outside_of_thresholds_per_device_days,
        _type_hint: number}]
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
    single_value_title: 'Storage: Total Time Outside of Thresholds per Device (days)'
    defaults_version: 1
    hidden_fields: [sum_of_days_excursion_duration, device_count]
    listen:
      Storage Recorded Month: storage_scoring.recorded_month
      Company Name: company.name
    row: 254
    col: 12
    width: 12
    height: 10
  - title: Storage Volatility Ratings
    name: Storage Volatility Ratings
    model: parsyl
    explore: container
    type: looker_column
    fields: [storage_volatility.weekly_rating, storage_volatility.recorded_month,
      count_of_container_id]
    pivots: [storage_volatility.weekly_rating]
    fill_fields: [storage_volatility.recorded_month]
    filters:
      storage_volatility.weekly_rating: NOT NULL
    sorts: [storage_volatility.weekly_rating, storage_volatility.recorded_month desc]
    limit: 500
    column_limit: 50
    dynamic_fields: [{measure: sum_of_days_excursion_duration, based_on: temp_excursion_insurance.days_excursion_duration,
        expression: '', label: Sum of Days Excursion Duration, type: sum, _kind_hint: measure,
        _type_hint: number}, {category: measure, expression: '', label: Device Count,
        based_on: device.id, _kind_hint: measure, measure: device_count, type: count_distinct,
        _type_hint: number}, {category: table_calculation, expression: "${sum_of_days_excursion_duration}/${device_count}",
        label: 'Storage: Time Outside of Thresholds per Device (days)', value_format: !!null '',
        value_format_name: decimal_2, _kind_hint: measure, table_calculation: storage_time_outside_of_thresholds_per_device_days,
        _type_hint: number, is_disabled: true}, {measure: count_of_container_id, based_on: storage_volatility.container_id,
        expression: '', label: Count of Container ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}]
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
    stacking: normal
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
    y_axes: [{label: Storage Asset Count, orientation: left, series: [{axisId: 1 -
              count_of_container_id, id: 1 - count_of_container_id, name: '1'}, {
            axisId: 2 - count_of_container_id, id: 2 - count_of_container_id, name: '2'},
          {axisId: 3 - count_of_container_id, id: 3 - count_of_container_id, name: '3'}],
        showLabels: true, showValues: true, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
    series_types: {}
    series_colors:
      1 - count_of_container_id: "#FED774"
      2 - count_of_container_id: "#26ADF0"
    series_labels:
      1 - count_of_container_id: Low Weekly Volatility
      2 - count_of_container_id: Medium Weekly Volatility
      3 - count_of_container_id: High Weekly Volatility
    custom_color_enabled: true
    show_single_value_title: true
    single_value_title: 'Storage: Total Time Outside of Thresholds per Device (days)'
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    defaults_version: 1
    hidden_fields: []
    listen:
      Storage Recorded Month: storage_scoring.recorded_month
      Company Name: company.name
    row: 280
    col: 0
    width: 24
    height: 17
  - title: Top 5 Most Volatile Assets in the Last Month
    name: Top 5 Most Volatile Assets in the Last Month
    model: parsyl
    explore: container
    type: looker_grid
    fields: [storage_volatility.recorded_month, container_place.container_id, sum_of_weekly_rating]
    filters:
      storage_volatility.recorded_month: 1 months
    sorts: [sum_of_weekly_rating desc]
    limit: 5
    column_limit: 50
    dynamic_fields: [{measure: sum_of_days_excursion_duration, based_on: temp_excursion_insurance.days_excursion_duration,
        expression: '', label: Sum of Days Excursion Duration, type: sum, _kind_hint: measure,
        _type_hint: number}, {category: measure, expression: '', label: Device Count,
        based_on: device.id, _kind_hint: measure, measure: device_count, type: count_distinct,
        _type_hint: number}, {category: table_calculation, expression: "${sum_of_days_excursion_duration}/${device_count}",
        label: 'Storage: Time Outside of Thresholds per Device (days)', value_format: !!null '',
        value_format_name: decimal_2, _kind_hint: measure, table_calculation: storage_time_outside_of_thresholds_per_device_days,
        _type_hint: number, is_disabled: true}, {measure: sum_of_weekly_rating, based_on: storage_volatility.weekly_rating,
        expression: '', label: Sum of Weekly Rating, type: sum, _kind_hint: measure,
        _type_hint: number}]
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
      1 - count_of_container_id: Low Weekly Volatility
      2 - count_of_container_id: Medium Weekly Volatility
      3 - count_of_container_id: High Weekly Volatility
      container_place.container_id: Asset ID
    series_cell_visualizations:
      sum_of_weekly_rating:
        is_active: true
    x_axis_gridlines: false
    y_axis_gridlines: true
    y_axes: [{label: Storage Asset Count, orientation: left, series: [{axisId: 1 -
              count_of_container_id, id: 1 - count_of_container_id, name: '1'}, {
            axisId: 2 - count_of_container_id, id: 2 - count_of_container_id, name: '2'},
          {axisId: 3 - count_of_container_id, id: 3 - count_of_container_id, name: '3'}],
        showLabels: true, showValues: true, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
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
    legend_position: center
    series_types: {}
    point_style: none
    series_colors:
      1 - count_of_container_id: "#FED774"
      2 - count_of_container_id: "#26ADF0"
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
    single_value_title: 'Storage: Total Time Outside of Thresholds per Device (days)'
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    defaults_version: 1
    hidden_fields: [sum_of_weekly_rating]
    listen:
      Company Name: company.name
    row: 275
    col: 0
    width: 24
    height: 5
  - title: Storage Scoring
    name: Storage Scoring
    model: parsyl
    explore: container
    type: looker_donut_multiples
    fields: [storage_scoring.main_severity, storage_asset_count_1, storage_scoring.recorded_month]
    pivots: [storage_scoring.main_severity]
    fill_fields: [storage_scoring.recorded_month]
    filters:
      storage_scoring.main_severity: NOT NULL
    sorts: [storage_scoring.main_severity, storage_scoring.recorded_month desc]
    limit: 500
    column_limit: 50
    dynamic_fields: [{category: table_calculation, expression: "${total_time_outside_thresholds_days}/${storage_asset_count}",
        label: 'Time Outside of Thresholds per Storage Asset ', value_format: !!null '',
        value_format_name: decimal_0, _kind_hint: measure, table_calculation: time_outside_of_thresholds_per_storage_asset,
        _type_hint: number, is_disabled: true}, {category: measure, expression: '',
        label: Storage Asset Count, based_on: storage_volatility.container_id, _kind_hint: measure,
        measure: storage_asset_count, type: count_distinct, _type_hint: number}, {
        measure: sum_of_weekly_rating, based_on: storage_volatility.weekly_rating,
        expression: '', label: Sum of Weekly Rating, type: sum, _kind_hint: measure,
        _type_hint: number}, {category: measure, expression: '', label: Storage Asset
          Count, based_on: storage_scoring.container_id, _kind_hint: measure, measure: storage_asset_count_1,
        type: count_distinct, _type_hint: number}]
    query_timezone: America/Denver
    show_value_labels: false
    font_size: 12
    charts_across: 1
    series_colors:
      1 - storage_asset_count: "#26ADF0"
      1 - storage_asset_count_1: "#3af043"
      3 - storage_asset_count_1: "#e02f3d"
    series_labels:
      1 - storage_asset_count: Low Weekly Volatility
      3 - storage_asset_count: High Weekly Volatility
      2 - storage_asset_count: Medium Weekly Volatility
      storage_volatility.container_id: Asset ID
      1 - storage_asset_count_1: Storage Assets with No or Minor Temp Abuse Detected
      2 - storage_asset_count_1: Storage Assets with Only Warnings Detected
      3 - storage_asset_count_1: Storage Assets with Alarms Detected
    show_sql_query_menu_options: false
    show_totals: true
    show_row_totals: true
    show_view_names: false
    show_row_numbers: true
    transpose: false
    truncate_text: true
    truncate_header: false
    size_to_fit: true
    series_cell_visualizations:
      sum_of_weekly_rating:
        is_active: true
    table_theme: white
    limit_displayed_rows: false
    enable_conditional_formatting: false
    header_text_alignment: left
    header_font_size: '12'
    rows_font_size: '12'
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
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
    stacking: normal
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
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    single_value_title: Alarm Count (storage)
    defaults_version: 1
    hidden_fields: []
    hide_totals: false
    hide_row_totals: false
    listen:
      Storage Recorded Month: storage_scoring.recorded_month
      Company Name: company.name
    row: 304
    col: 0
    width: 24
    height: 17
  - name: ''
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Statement of Purpose\n\n##This dashboard provides a performance overview\
      \ for the customer you choose from the \"Company Name\" dropdown. Routes, shipment\
      \ origins, shipment arrival months, and storage recorded months are also configurable.\
      \ When you choose a \"Company Name\", you will see data from any shipment that\
      \ company has visibility into, according to their web app settings. "
    row: 0
    col: 0
    width: 24
    height: 7
  - name: " (2)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Overall Performance Stats"
    row: 7
    col: 0
    width: 24
    height: 6
  - name: " (3)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Shipment Route Scoring \n\n##Shipments are scored red if any alarms\
      \ are detected, yellow if only warnings (and no alarms) are detected, and green\
      \ if no (or minor) temperature abuse is detected. \n\n##Routes with the largest\
      \ green bars see the least amount of temperature abuse in comparison to other\
      \ routes. "
    row: 113
    col: 0
    width: 24
    height: 9
  - name: " (4)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Storage"
    row: 241
    col: 0
    width: 24
    height: 4
  - name: " (5)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: |-
      #Storage Volatility

      ##Storage assets are marked as high volatility if their weekly changes in average, min, and max temperature are above the 90th percentile in comparison to other Parsyl-monitored assets.

      ##Storage assets are marked as medium volatility if their weekly changes in average, min, and max temperature are between the 75th and 90th percentile in comparison to other Parsyl-monitored assets.

      ##Storage assets are marked as low volatility if their weekly changes in average, min, and max temperature are below the 75th percentile in comparison to other Parsyl-monitored assets.
    row: 264
    col: 0
    width: 24
    height: 11
  - name: " (6)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: |-
      #Storage Monthly Scoring

      ##Storage assets are scored red if any alarms are detected, yellow if only warnings (and no alarms) are detected, and green if no (or minor) temperature abuse is detected in a given month.

      ##Months with the largest green sections see the least amount of temperature abuse in comparison to other months.
    row: 297
    col: 0
    width: 24
    height: 7
  - name: " (7)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Origin Metrics"
    row: 144
    col: 0
    width: 24
    height: 6
  - name: " (8)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Route Metrics"
    row: 25
    col: 0
    width: 24
    height: 5
  - name: " (9)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Destination Metrics"
    row: 172
    col: 0
    width: 24
    height: 6
  - name: " (10)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Selected Monthly Metrics"
    row: 208
    col: 0
    width: 24
    height: 6
  filters:
  - name: Company Name
    title: Company Name
    type: field_filter
    default_value: Restaurant Depot - Western Region
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: popover
    model: parsyl
    explore: insurance
    listens_to_filters: [Route]
    field: stakeholder_mapping.company_name
  - name: Route
    title: Route
    type: field_filter
    default_value: "-NULL"
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: insurance
    listens_to_filters: [Company Name]
    field: insurance.route
  - name: Shipment Origin
    title: Shipment Origin
    type: field_filter
    default_value: '"Dreisbach Crossdock - Richmond, CA"'
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: insurance
    listens_to_filters: [Company Name, Route]
    field: insurance.origin
  - name: Shipment Arrival Month
    title: Shipment Arrival Month
    type: field_filter
    default_value: 4 month
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: insurance
    listens_to_filters: []
    field: insurance.end_date_month
  - name: Storage Recorded Month
    title: Storage Recorded Month
    type: field_filter
    default_value: 6 month
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: container
    listens_to_filters: []
    field: storage_scoring.recorded_month
