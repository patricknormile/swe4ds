- dashboard: quarterly_business_review_qa_copy
  title: Quarterly Business Review (QA Copy)
  layout: newspaper
  preferred_viewer: dashboards-next
  description: ''
  preferred_slug: unrbX6YVoeVOr4Depe8Rtx
  elements:
  - title: Avg Shipment Duration
    name: Avg Shipment Duration
    model: qa
    explore: insurance
    type: single_value
    fields: [shipment_qa.duration_days_measure]
    filters:
      shipment_qa.end_date_date: after 2018/01/01
    limit: 500
    dynamic_fields: [{category: table_calculation, expression: "${shipment_qa.duration_days_measure}",
        label: New Calculation, value_format: !!null '', value_format_name: decimal_1,
        _kind_hint: measure, table_calculation: new_calculation, _type_hint: number}]
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Average Shipment Duration (Days)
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
    hidden_fields: [shipment_qa.duration_days_measure]
    listen:
      Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 23
    col: 11
    width: 12
    height: 6
  - title: Overall Above/Below Spec Time (shipments)
    name: Overall Above/Below Spec Time (shipments)
    model: qa
    explore: insurance
    type: looker_pie
    fields: [temp_excursion_insurance_qa.minutes_excursion_duration, temp_excursion_insurance_qa.polarity_string,
      shipment_count]
    filters:
      shipment_qa.id: "-NULL"
      temp_excursion_insurance_qa.exc_stop_date_date: after 2018/01/01
      temp_excursion_insurance_qa.exc_stop_date_month: NOT NULL
      temp_excursion_insurance_qa.polarity_string: "-NULL"
    sorts: [temp_excursion_insurance_qa.minutes_excursion_duration desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment_qa.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: 'round(${temp_excursion_insurance_qa.minutes_excursion_duration}/${shipment_count},3)',
        label: Average Elapsed Excursion Minutes per Shipment, value_format: !!null '',
        value_format_name: !!null '', _kind_hint: measure, table_calculation: average_elapsed_excursion_minutes_per_shipment,
        _type_hint: number, is_disabled: true}]
    value_labels: legend
    label_type: labPer
    series_colors:
      temp_excursion_insurance_qa.minutes_excursion_duration: "#013553"
      average_elapsed_excursion_minutes_per_shipment: "#0C6189"
      below: "#26ADF0"
      above: "#f01218"
    series_labels:
      above: Hot Excursions
      below: Cold Excursions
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
    x_axis_label: Excursion Type (above/below spec)
    series_types: {}
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    defaults_version: 1
    hidden_fields: [shipment_count]
    hidden_points_if_no: []
    show_null_points: true
    interpolation: linear
    listen:
      Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 35
    col: 11
    width: 12
    height: 6
  - title: 'Journey Time by Route (days) '
    name: 'Journey Time by Route (days) '
    model: qa
    explore: insurance
    type: marketplace_viz_packed_bubble::packed_bubble-marketplace
    fields: [shipment_qa.med_duration, shipment_qa.route, shipment_qa.duration_days_measure]
    filters:
      shipment_qa.end_date_date: after 2018/01/01
    sorts: [shipment_qa.med_duration desc]
    limit: 500
    query_timezone: America/Denver
    hidden_fields: []
    hidden_points_if_no: []
    series_labels: {}
    show_view_names: false
    color_by_type: gradient
    toColor: ["#26ADF0", "#FED774", "#0C6189", "#013553", "#EFF9FE", "#83565A"]
    value_labels: true
    value_titles: true
    font_size_value: '12'
    font_size_label: '12'
    size_by: shipment_qa.med_duration
    color_by: shipment_qa.duration_days_measure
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
    y_axis_labels: [Duration (Days)]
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
    defaults_version: 0
    series_types: {}
    up_color: false
    down_color: false
    total_color: false
    listen:
      Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 44
    col: 0
    width: 24
    height: 12
  - name: ''
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Destination Metrics"
    row: 173
    col: 0
    width: 24
    height: 4
  - name: " (2)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: |-
      ##Statement of Purpose

      ####This dashboard is intended to provide a performance review for any customer's shipment and/or storage monitored with Parsyl, on a quarterly basis. Customers may be chosen from the drop down above, and "shipment arrival month" may be changed at any time to reflect the current or previous quarters.

      ####It is recommended that the user specify exact dates in the "Shipment Arrival Month" filter for quarterly analysis for the highest possible accuracy.
    row: 0
    col: 0
    width: 24
    height: 5
  - name: " (3)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Overall Performance Stats"
    row: 20
    col: 0
    width: 23
    height: 3
  - title: Shipment Volume by Month
    name: Shipment Volume by Month
    model: qa
    explore: insurance
    type: looker_line
    fields: [shipment_qa.end_date_month, shipment_count]
    fill_fields: [shipment_qa.end_date_month]
    sorts: [shipment_qa.end_date_month desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment_qa.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number}]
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
    point_style: circle
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    show_null_points: true
    interpolation: linear
    x_axis_label: Shipment Arrival Month
    series_colors:
      shipment_count: "#0C6189"
    defaults_version: 1
    listen:
      Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 209
    col: 0
    width: 24
    height: 12
  - name: " (4)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "\n"
    row: 301
    col: 18
    width: 6
    height: 3
  - name: Alarm % by Route
    title: Alarm % by Route
    merged_queries:
    - model: qa
      explore: insurance
      type: looker_grid
      fields: [shipment_count_had_an_alarm, shipment_qa.route]
      filters:
        temp_excursion_insurance_qa.severity: '2'
      sorts: [shipment_count_had_an_alarm desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (had
            an alarm), based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count_had_an_alarm,
          type: count_distinct, _type_hint: number}]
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
      header_font_size: 12
      rows_font_size: 12
      conditional_formatting_include_totals: false
      conditional_formatting_include_nulls: false
      defaults_version: 1
    - model: qa
      explore: insurance
      type: looker_column
      fields: [shipment_count_overall, shipment_qa.route]
      filters:
        shipment_qa.destination: "-NULL"
      sorts: [shipment_count_overall desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (Overall),
          based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count_overall,
          type: count_distinct, _type_hint: number}]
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
      defaults_version: 1
      join_fields:
      - field_name: shipment_qa.route
        source_field_name: shipment_qa.route
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: false
    y_axes: [{label: "% of Shipments With an Alarm", orientation: left, series: [
          {axisId: alarm_percentage, id: alarm_percentage, name: Alarm Percentage}],
        showLabels: true, showValues: true, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
    show_y_axis_labels: true
    show_y_axis_ticks: true
    y_axis_tick_density: default
    y_axis_tick_density_custom: 5
    show_x_axis_label: true
    x_axis_label: Shipment Route
    show_x_axis_ticks: true
    y_axis_scale_mode: linear
    x_axis_reversed: false
    y_axis_reversed: false
    plot_size_by_field: false
    trellis: ''
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
    font_size: '40'
    series_types: {}
    point_style: circle_outline
    series_point_styles:
      alarm_percentage: square
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    legend: left
    label_value: 'on'
    center_value: 'off'
    color_range: ["#26ADF0", "#FED774", "#0C6189", "#013553", "#53ffe0", "#83565A",
      "#2956f0", "#f0b134", "#9359f0", "#ffe952"]
    inner_circle_color: "#ffffff"
    text_color: "#000000"
    threshold: 0.2
    label_size: 10
    chart_size: 100%
    custom_color_enabled: true
    show_single_value_title: true
    single_value_title: "% of Shipments with At Least One Alarm"
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    show_null_points: false
    interpolation: linear
    type: looker_bar
    hidden_fields: [shipment_count_had_an_alarm, shipment_count_overall, percent_of_shipments_with_no_alarm]
    sorts: [percent_of_shipments_with_an_alarm desc]
    dynamic_fields: [{category: table_calculation, expression: "${shipment_count_had_an_alarm}/${shipment_count_overall}",
        label: Percent of Shipments With an Alarm, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: percent_of_shipments_with_an_alarm,
        _type_hint: number}, {category: table_calculation, expression: '1-${percent_of_shipments_with_an_alarm}',
        label: Percent of Shipments with No Alarm, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: percent_of_shipments_with_no_alarm,
        _type_hint: number}]
    listen:
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 67
    col: 0
    width: 24
    height: 17
  - name: " (5)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Storage"
    row: 231
    col: 0
    width: 24
    height: 3
  - name: "% of Shipments with At Least One Alarm"
    title: "% of Shipments with At Least One Alarm"
    merged_queries:
    - model: qa
      explore: insurance
      type: looker_grid
      fields: [shipment_count_had_an_alarm, shipment_qa.end_date_month]
      fill_fields: [shipment_qa.end_date_month]
      filters:
        temp_excursion_insurance_qa.severity: '2'
        shipment_qa.end_date_month: 1 months
      sorts: [shipment_count_had_an_alarm desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (had
            an alarm), based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count_had_an_alarm,
          type: count_distinct, _type_hint: number}]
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
      header_font_size: 12
      rows_font_size: 12
      conditional_formatting_include_totals: false
      conditional_formatting_include_nulls: false
      defaults_version: 1
    - model: qa
      explore: insurance
      type: table
      fields: [shipment_count_overall, shipment_qa.end_date_month]
      fill_fields: [shipment_qa.end_date_month]
      filters:
        shipment_qa.end_date_month: 1 months
      sorts: [shipment_qa.end_date_month desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (Overall),
          based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count_overall,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment_qa.end_date_month
        source_field_name: shipment_qa.end_date_month
    custom_color_enabled: true
    show_single_value_title: true
    single_value_title: "% of Shipments with At Least One Alarm This Month"
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: false
    y_axes: [{label: "% of Shipments With an Alarm", orientation: left, series: [
          {axisId: alarm_percentage, id: alarm_percentage, name: Alarm Percentage}],
        showLabels: true, showValues: true, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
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
    font_size: '40'
    series_types: {}
    point_style: circle_outline
    series_point_styles:
      alarm_percentage: square
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    show_null_points: false
    interpolation: linear
    legend: 'off'
    label_value: 'on'
    center_value: 'off'
    color_range: ["#26ADF0", "#FED774", "#0C6189", "#013553", "#53ffe0", "#83565A",
      "#2956f0", "#f0b134", "#9359f0", "#ffe952"]
    inner_circle_color: "#ffffff"
    text_color: "#000000"
    threshold: 0.2
    label_size: 10
    chart_size: 100%
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    type: single_value
    hidden_fields: [shipment_count_had_an_alarm, shipment_count_overall, percent_of_shipments_with_no_alarm]
    sorts: [percent_of_shipments_with_an_alarm desc]
    dynamic_fields: [{category: table_calculation, expression: "${shipment_count_had_an_alarm}/${shipment_count_overall}",
        label: Percent of Shipments With an Alarm, value_format: !!null '', value_format_name: percent_1,
        _kind_hint: measure, table_calculation: percent_of_shipments_with_an_alarm,
        _type_hint: number}, {category: table_calculation, expression: '1-${percent_of_shipments_with_an_alarm}',
        label: Percent of Shipments with No Alarm, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: percent_of_shipments_with_no_alarm,
        _type_hint: number}]
    listen:
    - Company Name: stakeholder_mapping.company_name
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    - Company Name: stakeholder_mapping.company_name
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 29
    col: 0
    width: 11
    height: 6
  - name: Alarm % by Origin
    title: Alarm % by Origin
    merged_queries:
    - model: qa
      explore: insurance
      type: looker_grid
      fields: [shipment_count_had_an_alarm, shipment_qa.origin]
      filters:
        shipment_qa.destination: "-NULL"
        temp_excursion_insurance_qa.severity: '2'
      sorts: [shipment_count_had_an_alarm desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (had
            an alarm), based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count_had_an_alarm,
          type: count_distinct, _type_hint: number}]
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
      header_font_size: 12
      rows_font_size: 12
      conditional_formatting_include_totals: false
      conditional_formatting_include_nulls: false
      defaults_version: 1
    - model: qa
      explore: insurance
      type: looker_column
      fields: [shipment_count_overall, shipment_qa.origin]
      filters:
        shipment_qa.destination: "-NULL"
      sorts: [shipment_count_overall desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (Overall),
          based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count_overall,
          type: count_distinct, _type_hint: number}]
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
      defaults_version: 1
      join_fields:
      - field_name: shipment_qa.origin
        source_field_name: shipment_qa.origin
    show_value_labels: false
    font_size: 20
    charts_across: 1
    series_colors:
      percent_of_shipments_with_an_alarm: "#f03639"
      percent_of_shipments_with_no_alarm: "#4eff69"
    legend: left
    label_value: 'on'
    center_value: 'off'
    color_range: ["#26ADF0", "#FED774", "#0C6189", "#013553", "#53ffe0", "#83565A",
      "#2956f0", "#f0b134", "#9359f0", "#ffe952"]
    inner_circle_color: "#ffffff"
    text_color: "#000000"
    threshold: 0.2
    label_size: 10
    chart_size: 100%
    custom_color_enabled: true
    show_single_value_title: true
    single_value_title: "% of Shipments with At Least One Alarm"
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: false
    y_axes: [{label: "% of Shipments With an Alarm", orientation: left, series: [
          {axisId: alarm_percentage, id: alarm_percentage, name: Alarm Percentage}],
        showLabels: true, showValues: true, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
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
    point_style: circle_outline
    series_point_styles:
      alarm_percentage: square
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    show_null_points: false
    interpolation: linear
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    type: looker_donut_multiples
    hidden_fields: [shipment_count_had_an_alarm, shipment_count_overall]
    sorts: [percent_of_shipments_with_an_alarm desc]
    dynamic_fields: [{category: table_calculation, expression: "${shipment_count_had_an_alarm}/${shipment_count_overall}",
        label: Percent of Shipments With an Alarm, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: percent_of_shipments_with_an_alarm,
        _type_hint: number}, {category: table_calculation, expression: '1-${percent_of_shipments_with_an_alarm}',
        label: Percent of Shipments with No Alarm, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: percent_of_shipments_with_no_alarm,
        _type_hint: number}]
    listen:
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 152
    col: 0
    width: 24
    height: 21
  - name: Alarm % by Destination
    title: Alarm % by Destination
    merged_queries:
    - model: qa
      explore: insurance
      type: table
      fields: [shipment_count_had_an_alarm, shipment_qa.destination]
      filters:
        temp_excursion_insurance_qa.severity: '2'
        shipment_qa.destination: "-NULL"
      sorts: [shipment_count_had_an_alarm desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (had
            an alarm), based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count_had_an_alarm,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
    - model: qa
      explore: insurance
      type: table
      fields: [shipment_count_no_alarms, shipment_qa.destination]
      filters:
        temp_excursion_insurance_qa.severity: not 2
        shipment_qa.destination: "-NULL"
      sorts: [shipment_count_no_alarms desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (No
            Alarms), based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count_no_alarms,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment_qa.destination
        source_field_name: shipment_qa.destination
    show_value_labels: false
    font_size: 25
    charts_across: 1
    series_colors:
      percent_of_shipments_with_an_alarm: "#f04f1e"
      percent_of_shipments_with_no_alarm: "#4bff51"
    legend: 'off'
    label_value: 'on'
    center_value: 'off'
    color_range: ["#9E0041", "#C32F4B", "#E1514B", "#F47245", "#FB9F59", "#FEC574",
      "#FAE38C", "#EAF195", "#C7E89E", "#9CD6A4", "#6CC4A4", "#4D9DB4", "#4776B4",
      "#5E4EA1"]
    inner_circle_color: "#ffffff"
    text_color: "#000000"
    threshold: 0.2
    label_size: 10
    chart_size: 100%
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: false
    y_axes: [{label: "% of Shipments With an Alarm", orientation: left, series: [
          {axisId: alarm_percentage, id: alarm_percentage, name: Alarm Percentage}],
        showLabels: true, showValues: true, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
    show_y_axis_labels: true
    show_y_axis_ticks: true
    y_axis_tick_density: default
    y_axis_tick_density_custom: 5
    show_x_axis_label: true
    x_axis_label: Shipment Destination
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
    point_style: circle_outline
    series_point_styles:
      alarm_percentage: square
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    show_null_points: false
    interpolation: linear
    type: looker_donut_multiples
    hidden_fields: [shipment_count_had_an_alarm, shipment_count_no_alarms]
    sorts: [percent_of_shipments_with_an_alarm desc]
    dynamic_fields: [{category: table_calculation, expression: "${shipment_count_had_an_alarm}/(${shipment_count_had_an_alarm}+${shipment_count_no_alarms})",
        label: Percent of Shipments With an Alarm, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: percent_of_shipments_with_an_alarm,
        _type_hint: number}, {category: table_calculation, expression: "${shipment_count_no_alarms}/(${shipment_count_had_an_alarm}+${shipment_count_no_alarms})",
        label: Percent of Shipments with No Alarm, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: percent_of_shipments_with_no_alarm,
        _type_hint: number}]
    listen:
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 188
    col: 0
    width: 24
    height: 18
  - name: " (6)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Storage Monthly Scoring\n\n####Storage assets are assigned a monthly\
      \ score based on the presence or absence of temperature alarms and warnings.\
      \ These charts count up the number of assets achieving each score in any given\
      \ month.\n\n####Assets are given a red rating if alarms are detected, a yellow\
      \ rating if only warnings are detected, and a green rating if no temperature\
      \ abuse is detected at all. "
    row: 269
    col: 0
    width: 24
    height: 6
  - name: " (7)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Storage Volatility\n\n####Storage assets are assigned a volatility\
      \ score based on weekly changes in average, minimum, and maximum temperature.\
      \ \n\n####Those changes are then compared to all other Parsyl-monitored assets.\
      \ These weekly changes are then rolled up to the monthly level, and the number\
      \ of assets receiving each score that month are counted and displayed.\n\n####Assets\
      \ receive a gold rating if their weekly changes in all temperature metrics are\
      \ below the 75th percentile.\n\n\n####Assets receive a light blue rating if\
      \ their weekly changes in all temperature metrics are between the 75th and 90th\
      \ percentile. \n\n####Assets receive a navy blue rating if their weekly changes\
      \ in all temperature metrics are above the 90th percentile.\n"
    row: 246
    col: 0
    width: 24
    height: 7
  - name: " (8)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Shipment Route Scoring\n\n####Individual shipments are assigned a\
      \ quality score based on the presence or absence of alarms and warnings over\
      \ the course of a shipment, regardless of their frequency. \n\n####Shipments\
      \ are scored red if any alarms are detected, yellow if only warnings (and no\
      \ alarms) are detected, and green if no temperature abuse is detected. No temperature\
      \ abuse is defined as either no time outside of spec, or only minor excursions\
      \ recorded that do not rise to the level of alarms or warnings.\n\n\n####The\
      \ number of shipments receiving each score is then counted up by route, and\
      \ the donut chart below reflects the number of shipments along each route receiving\
      \ each possible score. "
    row: 112
    col: 0
    width: 24
    height: 6
  - name: Alarm % by Arrival Month
    title: Alarm % by Arrival Month
    merged_queries:
    - model: qa
      explore: insurance
      type: table
      fields: [shipment_qa.end_date_month, shipment_count_had_an_alarm]
      fill_fields: [shipment_qa.end_date_month]
      filters:
        temp_excursion_insurance_qa.severity: '2'
      sorts: [shipment_qa.end_date_month desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (had
            an alarm), based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count_had_an_alarm,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
    - model: qa
      explore: insurance
      type: table
      fields: [shipment_qa.end_date_month, shipment_count_no_alarms]
      fill_fields: [shipment_qa.end_date_month]
      filters:
        temp_excursion_insurance_qa.severity: not 2
      sorts: [shipment_qa.end_date_month desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (No
            Alarms), based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count_no_alarms,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment_qa.end_date_month
        source_field_name: shipment_qa.end_date_month
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: false
    y_axes: [{label: "% of Shipments With an Alarm", orientation: left, series: [
          {axisId: alarm_percentage, id: alarm_percentage, name: Alarm Percentage}],
        showLabels: true, showValues: true, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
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
    point_style: circle_outline
    series_point_styles:
      alarm_percentage: square
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    show_null_points: false
    interpolation: linear
    type: looker_line
    hidden_fields: [shipment_count_had_an_alarm, shipment_count_no_alarms]
    dynamic_fields: [{category: table_calculation, expression: "${shipment_count_had_an_alarm}/(${shipment_count_had_an_alarm}+${shipment_count_no_alarms})",
        label: Alarm Percentage, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: alarm_percentage, _type_hint: number}]
    listen:
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 221
    col: 0
    width: 24
    height: 10
  - name: " (9)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Route Metrics"
    row: 41
    col: 0
    width: 24
    height: 3
  - name: " (10)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Origin Metrics"
    row: 137
    col: 0
    width: 24
    height: 4
  - name: Alarm Count & Shipment Count by Route
    title: Alarm Count & Shipment Count by Route
    merged_queries:
    - model: qa
      explore: insurance
      type: table
      fields: [shipment_qa.route, shipment_count]
      sorts: [shipment_count desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count,
          based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count, type: count_distinct,
          _type_hint: number}]
      query_timezone: America/Denver
    - model: qa
      explore: insurance
      type: table
      fields: [shipment_qa.route, alarm_count]
      filters:
        temp_excursion_insurance_qa.severity: '2'
      sorts: [alarm_count desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Alarm Count, based_on: temp_excursion_insurance_qa.exc_id,
          _kind_hint: measure, measure: alarm_count, type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment_qa.route
        source_field_name: shipment_qa.route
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
    series_types:
      shipment_count: line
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
    type: looker_column
    sorts: [alarm_count desc]
    listen:
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 56
    col: 0
    width: 24
    height: 11
  - title: Alarms This Month
    name: Alarms This Month
    model: qa
    explore: insurance
    type: single_value
    fields: [count_of_exc_id, temp_excursion_insurance_qa.exc_start_date_month]
    fill_fields: [temp_excursion_insurance_qa.exc_start_date_month]
    filters:
      temp_excursion_insurance_qa.severity: '2'
      temp_excursion_insurance_qa.exc_start_date_month: 2 months
    sorts: [temp_excursion_insurance_qa.exc_start_date_month desc]
    limit: 500
    dynamic_fields: [{measure: count_of_exc_id, based_on: temp_excursion_insurance_qa.exc_id,
        expression: '', label: Count of Exc ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}]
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
    comparison_label: Alarms Last Month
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
    defaults_version: 1
    series_types: {}
    hidden_fields: [temp_excursion_insurance_qa.exc_start_date_month]
    listen:
      Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 35
    col: 0
    width: 11
    height: 6
  - name: Shipment Count and Alarm Count by Destination
    title: Shipment Count and Alarm Count by Destination
    merged_queries:
    - model: qa
      explore: insurance
      type: table
      fields: [shipment_count, shipment_qa.destination]
      sorts: [shipment_count desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count,
          based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count, type: count_distinct,
          _type_hint: number}]
      query_timezone: America/Denver
    - model: qa
      explore: insurance
      type: table
      fields: [alarm_count, shipment_qa.destination]
      filters:
        temp_excursion_insurance_qa.severity: '2'
      sorts: [alarm_count desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Alarm Count, based_on: temp_excursion_insurance_qa.exc_id,
          _kind_hint: measure, measure: alarm_count, type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment_qa.destination
        source_field_name: shipment_qa.destination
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
    series_types:
      shipment_count: line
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
    type: looker_column
    sorts: [alarm_count desc]
    listen:
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 177
    col: 0
    width: 24
    height: 11
  - name: Shipment Alarm Count & Shipment Count by Origin
    title: Shipment Alarm Count & Shipment Count by Origin
    merged_queries:
    - model: qa
      explore: insurance
      type: table
      fields: [shipment_count, shipment_qa.origin]
      sorts: [shipment_qa.origin]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count,
          based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count, type: count_distinct,
          _type_hint: number}]
      query_timezone: America/Denver
    - model: qa
      explore: insurance
      type: table
      fields: [alarm_count, shipment_qa.origin]
      filters:
        temp_excursion_insurance_qa.severity: '2'
        shipment_qa.id: "-b2480130-caa1-4c5d-a135-f6ebb8165949"
      sorts: [alarm_count desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Alarm Count, based_on: temp_excursion_insurance_qa.exc_id,
          _kind_hint: measure, measure: alarm_count, type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment_qa.origin
        source_field_name: shipment_qa.origin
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
    series_types:
      shipment_count: line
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
    type: looker_column
    sorts: [alarm_count desc]
    listen:
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    - Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 141
    col: 0
    width: 24
    height: 11
  - title: "% In-Spec vs Out of Spec Time"
    name: "% In-Spec vs Out of Spec Time"
    model: qa
    explore: insurance
    type: looker_donut_multiples
    fields: [sum_of_minutes_duration, temp_excursion_insurance_qa.minutes_excursion_duration,
      company.name]
    filters:
      temp_excursion_insurance_qa.exc_stop_date_date: after 2018/01/01
    sorts: [sum_of_minutes_duration desc]
    limit: 500
    column_limit: 50
    dynamic_fields: [{category: measure, expression: '', label: Alarm Count, based_on: temp_excursion_insurance_qa.exc_id,
        _kind_hint: measure, measure: alarm_count, type: count_distinct, _type_hint: number},
      {category: measure, expression: '', label: Shipment Count, based_on: shipment_qa.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: 'round(${alarm_count}/${shipment_count},3)',
        label: Alarms per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: alarms_per_shipment, _type_hint: number,
        is_disabled: true}, {category: table_calculation, expression: "${temp_excursion_insurance_qa.minutes_excursion_duration}",
        label: Avg Elapsed Excursion Minutes, value_format: !!null '', value_format_name: decimal_1,
        _kind_hint: measure, table_calculation: avg_elapsed_excursion_minutes, _type_hint: number,
        is_disabled: true}, {measure: sum_of_minutes_duration, based_on: device_temp_recording_runs.minutes_duration,
        expression: '', label: Sum of Minutes Duration, type: sum, _kind_hint: measure,
        _type_hint: number}, {category: table_calculation, expression: "${temp_excursion_insurance_qa.minutes_excursion_duration}/${sum_of_minutes_duration}",
        label: "% of Out-of-Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: of_out_of_spec_time, _type_hint: number},
      {category: table_calculation, expression: '1-${of_out_of_spec_time}', label: "%\
          \ Of In-Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: of_in_spec_time, _type_hint: number}]
    query_timezone: America/Denver
    show_value_labels: false
    font_size: 12
    color_application:
      collection_id: parsyl
      palette_id: parsyl-categorical-0
      options:
        steps: 5
    series_colors:
      sum_of_minutes_duration: "#1bd167"
      temp_excursion_insurance_qa.minutes_excursion_duration: "#ff354d"
      of_in_spec_time: "#35bf30"
      of_out_of_spec_time: "#f03241"
    series_labels:
      sum_of_minutes_duration: In-Spec Time
      temp_excursion_insurance_qa.minutes_excursion_duration: Out-Of-Spec Time
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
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
    size_by_field: alarms_per_shipment
    plot_size_by_field: false
    trellis: ''
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
    series_types: {}
    point_style: circle
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    show_null_points: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    defaults_version: 1
    hidden_fields: [sum_of_minutes_duration, temp_excursion_insurance_qa.minutes_excursion_duration]
    interpolation: linear
    value_labels: legend
    label_type: labPer
    listen:
      Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 29
    col: 11
    width: 12
    height: 6
  - name: " (11)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Selected Monthly Metrics "
    row: 206
    col: 0
    width: 24
    height: 3
  - title: Hot vs Cold Excursions by Route
    name: Hot vs Cold Excursions by Route
    model: qa
    explore: insurance
    type: looker_donut_multiples
    fields: [temp_excursion_insurance_qa.minutes_excursion_duration, shipment_count, shipment_qa.route,
      temp_excursion_insurance_qa.polarity_string]
    pivots: [temp_excursion_insurance_qa.polarity_string]
    filters:
      shipment_qa.id: "-NULL"
      temp_excursion_insurance_qa.exc_stop_date_date: after 2018/01/01
      temp_excursion_insurance_qa.exc_stop_date_month: NOT NULL
      temp_excursion_insurance_qa.polarity_string: "-NULL"
    sorts: [temp_excursion_insurance_qa.minutes_excursion_duration desc 0, temp_excursion_insurance_qa.polarity_string]
    limit: 500
    column_limit: 50
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment_qa.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: 'round(${temp_excursion_insurance_qa.minutes_excursion_duration}/${shipment_count},3)',
        label: Average Elapsed Excursion Minutes per Shipment, value_format: !!null '',
        value_format_name: !!null '', _kind_hint: measure, table_calculation: average_elapsed_excursion_minutes_per_shipment,
        _type_hint: number, is_disabled: true}]
    show_value_labels: false
    font_size: 19
    charts_across: 1
    series_colors:
      temp_excursion_insurance_qa.minutes_excursion_duration: "#013553"
      average_elapsed_excursion_minutes_per_shipment: "#0C6189"
      below: "#26ADF0"
      above: "#f01218"
    series_labels:
      above: Hot Excursions
      below: Cold Excursions
    value_labels: legend
    label_type: labPer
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
    x_axis_label: Excursion Type (above/below spec)
    series_types: {}
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    defaults_version: 1
    hidden_fields: [shipment_count]
    hidden_points_if_no: []
    show_null_points: true
    interpolation: linear
    listen:
      Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 96
    col: 0
    width: 24
    height: 16
  - title: Shipment Scoring
    name: Shipment Scoring
    model: qa
    explore: insurance
    type: looker_donut_multiples
    fields: [shipment_qa.route, shipment_count, shipment_scoring.main_severity]
    pivots: [shipment_scoring.main_severity]
    filters:
      shipment_qa.destination: "-NULL"
      shipment_scoring.main_severity: NOT NULL
      shipment_qa.id: "-83b34c8b-bd05-436c-9686-c3656486eaf5"
    sorts: [shipment_count desc 0, shipment_scoring.main_severity]
    limit: 500
    column_limit: 50
    dynamic_fields: [{measure: max_of_main_severity, based_on: shipment_scoring.main_severity,
        expression: '', label: Max of Main Severity, type: max, _kind_hint: measure,
        _type_hint: number}, {category: measure, expression: '', label: Shipment Count,
        based_on: shipment_qa.id, _kind_hint: measure, measure: shipment_count, type: count_distinct,
        _type_hint: number}]
    query_timezone: America/Denver
    show_value_labels: false
    font_size: 18
    charts_across: 1
    series_colors:
      red_routes: "#f05451"
      green_routes: "#398a27"
      2 - shipment_count: "#FED774"
      3 - shipment_count: "#ff2b41"
      1 - shipment_count: "#34f04f"
    series_labels:
      red_routes: Alarms Detected
      yellow_routes: Only Warnings Detected
      green_routes: No Temperature Issues Detected
      2 - shipment_count: Shipments with Only Warnings Detected
      3 - shipment_count: Shipments with Alarms Detected
      1 - shipment_count: Shipments with No or Minor Temp Abuse Detected
    color_range: ["#4285F4", "#EA4335", "#FBBC04", "#34A852", "#5F6368"]
    color_by: root
    show_null_points: false
    value_format_override: ''
    show_percent: false
    arm_length: 25
    arm_weight: 50
    spinner_length: 100
    spinner_weight: 50
    angle: 90
    cutout: 50
    range_x: 1
    range_y: 1
    hidden_fields: []
    hidden_points_if_no: []
    show_view_names: false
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
    y_axes: [{label: '', orientation: bottom, series: [{axisId: red_routes, id: red_routes,
            name: Red Routes}, {axisId: yellow_routes, id: yellow_routes, name: Yellow
              Routes}, {axisId: green_routes, id: green_routes, name: Green Routes}],
        showLabels: true, showValues: false, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
    series_types: {}
    defaults_version: 1
    value_labels: legend
    label_type: labPer
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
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
    listen:
      Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 118
    col: 0
    width: 24
    height: 19
  - name: " (12)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "###N.B. Users will note that the shipment counts may not match the\
      \ web app exactly. This is because of several adjustments that the data stack\
      \ makes to shipment data to improve accuracy, listed below. \n\nYou may also\
      \ reference the [Shipment Table Documentation](https://dbt.data.parsyl.com/#!/model/model.parsyl.shipment)\
      \ to understand these filtering criteria more. \n\n* Shipments with no valid\
      \ start time are removed. \n\n* Shipments less than 1 hour in length are removed.\
      \ \n\n* Specifically for this report, shipments with no valid stop time are\
      \ also removed as all reporting is based around shipment arrival times. \n\n\
      * Shipment stop times are adjusted via machine learning to improve accuracy\
      \ and reduce instances of devices being left on to record ambient temperature\
      \ after the shipment has ended. \n\nTo provide some visibility into the machine\
      \ learning that is correcting stop times, the tiles below mark how many shipments\
      \ (based on your company and arrival month selections) have had their stop times\
      \ corrected forwards in time vs. backwards in time, so that users can understand\
      \ why shipment counts may not precisely match the web app, as some adjustments\
      \ are right at the month-end boundary."
    row: 5
    col: 0
    width: 24
    height: 9
  - title: 'Storage: Total Time Outside of Thresholds (days)'
    name: 'Storage: Total Time Outside of Thresholds (days)'
    model: qa
    explore: container
    type: single_value
    fields: [total_time_outside_thresholds_days]
    filters:
      temp_excursion_insurance_qa.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance_qa.exc_stop_date_date: after 2018/01/01
      container_place.container_id: "-NULL"
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Total Time Outside
          Thresholds (days), value_format: !!null '', value_format_name: decimal_0,
        based_on: temp_excursion_insurance_qa.elapsed_exc_days, _kind_hint: measure,
        measure: total_time_outside_thresholds_days, type: sum, _type_hint: number}]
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
    single_value_title: Time Outside Thresholds (days)
    defaults_version: 1
    listen:
      Storage Recorded Month: storage_scoring.recorded_month
      Company Name: company.name
    row: 234
    col: 0
    width: 12
    height: 6
  - title: 'Storage: Time Outside of Thresholds per Device (days)'
    name: 'Storage: Time Outside of Thresholds per Device (days)'
    model: qa
    explore: container
    type: single_value
    fields: [total_time_outside_thresholds_days, device_count]
    filters:
      temp_excursion_insurance_qa.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance_qa.exc_stop_date_date: after 2018/01/01
      container_place.container_id: "-NULL"
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Total Time Outside
          Thresholds (days), value_format: !!null '', value_format_name: decimal_0,
        based_on: temp_excursion_insurance_qa.elapsed_exc_days, _kind_hint: measure,
        measure: total_time_outside_thresholds_days, type: sum, _type_hint: number},
      {category: measure, expression: '', label: Device Count, based_on: device.id,
        _kind_hint: measure, measure: device_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: "${total_time_outside_thresholds_days}/${device_count}",
        label: Total Time Outside Thresholds per Device (days), value_format: !!null '',
        value_format_name: decimal_0, _kind_hint: measure, table_calculation: total_time_outside_thresholds_per_device_days,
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
    single_value_title: Time Outside Thresholds per Device (days)
    defaults_version: 1
    hidden_fields: [total_time_outside_thresholds_days, device_count]
    listen:
      Storage Recorded Month: storage_scoring.recorded_month
      Company Name: company.name
    row: 240
    col: 12
    width: 12
    height: 6
  - title: Time Outside of Thresholds per Storage Asset
    name: Time Outside of Thresholds per Storage Asset
    model: qa
    explore: container
    type: single_value
    fields: [total_time_outside_thresholds_days, storage_asset_count]
    filters:
      temp_excursion_insurance_qa.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance_qa.exc_stop_date_date: after 2018/01/01
      container_place.container_id: "-NULL"
    limit: 500
    dynamic_fields: [{category: table_calculation, expression: "${total_time_outside_thresholds_days}/${storage_asset_count}",
        label: 'Time Outside of Thresholds per Storage Asset ', value_format: !!null '',
        value_format_name: decimal_0, _kind_hint: measure, table_calculation: time_outside_of_thresholds_per_storage_asset,
        _type_hint: number}, {category: measure, expression: '', label: Total Time
          Outside Thresholds (days), value_format: !!null '', value_format_name: decimal_0,
        based_on: temp_excursion_insurance_qa.elapsed_exc_days, _kind_hint: measure,
        measure: total_time_outside_thresholds_days, type: sum, _type_hint: number},
      {category: measure, expression: '', label: Storage Asset Count, based_on: container_place.container_id,
        _kind_hint: measure, measure: storage_asset_count, type: count_distinct, _type_hint: number}]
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
    single_value_title: Time Outside Thresholds per Storage Asset (days)
    defaults_version: 1
    hidden_fields: [total_time_outside_thresholds_days, storage_asset_count]
    listen:
      Storage Recorded Month: storage_scoring.recorded_month
      Company Name: company.name
    row: 234
    col: 12
    width: 12
    height: 6
  - title: Alarm Count-Storage
    name: Alarm Count-Storage
    model: qa
    explore: container
    type: single_value
    fields: [count_of_exc_id]
    filters:
      temp_excursion_insurance_qa.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance_qa.exc_stop_date_date: after 2018/01/01
      container_place.container_id: "-NULL"
      temp_excursion_insurance_qa.severity: '2'
    limit: 500
    dynamic_fields: [{category: table_calculation, expression: "${total_time_outside_thresholds_days}/${storage_asset_count}",
        label: 'Time Outside of Thresholds per Storage Asset ', value_format: !!null '',
        value_format_name: decimal_0, _kind_hint: measure, table_calculation: time_outside_of_thresholds_per_storage_asset,
        _type_hint: number, is_disabled: true}, {category: measure, expression: '',
        label: Total Time Outside Thresholds (days), value_format: !!null '', value_format_name: decimal_0,
        based_on: temp_excursion_insurance_qa.elapsed_exc_days, _kind_hint: measure,
        measure: total_time_outside_thresholds_days, type: sum, _type_hint: number},
      {category: measure, expression: '', label: Storage Asset Count, based_on: container_place.container_id,
        _kind_hint: measure, measure: storage_asset_count, type: count_distinct, _type_hint: number},
      {measure: count_of_exc_id, based_on: temp_excursion_insurance_qa.exc_id, expression: '',
        label: Count of Exc ID, type: count_distinct, _kind_hint: measure, _type_hint: number}]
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
    single_value_title: Alarm Count (storage)
    defaults_version: 1
    hidden_fields: []
    listen:
      Storage Recorded Month: storage_scoring.recorded_month
      Company Name: company.name
    row: 240
    col: 0
    width: 12
    height: 6
  - title: Storage Volatility Ratings
    name: Storage Volatility Ratings
    model: qa
    explore: container
    type: looker_column
    fields: [storage_volatility.weekly_rating, storage_volatility.recorded_month,
      storage_asset_count]
    pivots: [storage_volatility.weekly_rating]
    fill_fields: [storage_volatility.recorded_month]
    filters:
      temp_excursion_insurance_qa.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance_qa.exc_stop_date_date: after 2018/01/01
      container_place.container_id: "-NULL"
      storage_volatility.weekly_rating: NOT NULL
    sorts: [storage_volatility.weekly_rating, storage_volatility.recorded_month desc]
    limit: 500
    dynamic_fields: [{category: table_calculation, expression: "${total_time_outside_thresholds_days}/${storage_asset_count}",
        label: 'Time Outside of Thresholds per Storage Asset ', value_format: !!null '',
        value_format_name: decimal_0, _kind_hint: measure, table_calculation: time_outside_of_thresholds_per_storage_asset,
        _type_hint: number, is_disabled: true}, {category: measure, expression: '',
        label: Storage Asset Count, based_on: storage_volatility.container_id, _kind_hint: measure,
        measure: storage_asset_count, type: count_distinct, _type_hint: number}]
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
    series_types: {}
    series_colors:
      1 - storage_asset_count: "#FED774"
      2 - storage_asset_count: "#26ADF0"
    series_labels:
      1 - storage_asset_count: Low Weekly Volatility
      3 - storage_asset_count: High Weekly Volatility
      2 - storage_asset_count: Medium Weekly Volatility
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Alarm Count (storage)
    defaults_version: 1
    hidden_fields: []
    listen:
      Storage Recorded Month: storage_scoring.recorded_month
      Company Name: company.name
    row: 253
    col: 0
    width: 16
    height: 16
  - title: Top 5 Most Volatile Assets in the Last Month
    name: Top 5 Most Volatile Assets in the Last Month
    model: qa
    explore: container
    type: looker_grid
    fields: [storage_volatility.recorded_month, storage_volatility.container_id, sum_of_weekly_rating]
    filters:
      temp_excursion_insurance_qa.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance_qa.exc_stop_date_date: after 2018/01/01
      container_place.container_id: "-NULL"
      storage_volatility.recorded_month: 1 months
    sorts: [storage_volatility.recorded_month]
    limit: 5
    dynamic_fields: [{category: table_calculation, expression: "${total_time_outside_thresholds_days}/${storage_asset_count}",
        label: 'Time Outside of Thresholds per Storage Asset ', value_format: !!null '',
        value_format_name: decimal_0, _kind_hint: measure, table_calculation: time_outside_of_thresholds_per_storage_asset,
        _type_hint: number, is_disabled: true}, {category: measure, expression: '',
        label: Storage Asset Count, based_on: storage_volatility.container_id, _kind_hint: measure,
        measure: storage_asset_count, type: count_distinct, _type_hint: number}, {
        measure: sum_of_weekly_rating, based_on: storage_volatility.weekly_rating,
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
      1 - storage_asset_count: Low Weekly Volatility
      3 - storage_asset_count: High Weekly Volatility
      2 - storage_asset_count: Medium Weekly Volatility
      storage_volatility.container_id: Asset ID
    series_cell_visualizations:
      sum_of_weekly_rating:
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
    stacking: normal
    legend_position: center
    series_types: {}
    point_style: none
    series_colors:
      1 - storage_asset_count: "#26ADF0"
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
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    single_value_title: Alarm Count (storage)
    defaults_version: 1
    hidden_fields: [sum_of_weekly_rating]
    listen:
      Company Name: company.name
    row: 253
    col: 16
    width: 8
    height: 8
  - title: Storage Scoring-Stoplight
    name: Storage Scoring-Stoplight
    model: qa
    explore: container
    type: looker_donut_multiples
    fields: [storage_scoring.main_severity, storage_asset_count_1, storage_scoring.recorded_month]
    pivots: [storage_scoring.main_severity]
    fill_fields: [storage_scoring.recorded_month]
    filters:
      temp_excursion_insurance_qa.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance_qa.exc_stop_date_date: after 2018/01/01
      container_place.container_id: "-NULL"
      storage_scoring.main_severity: NOT NULL
    sorts: [storage_scoring.main_severity, storage_scoring.recorded_month desc]
    limit: 500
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
    row: 275
    col: 0
    width: 24
    height: 26
  - title: Forwards-Corrected Stop Times Shipment Count
    name: Forwards-Corrected Stop Times Shipment Count
    model: qa
    explore: insurance
    type: single_value
    fields: [shipment_count]
    filters:
      shipment_qa.stop_correction_attempted: 'Yes'
      shipment_qa.stop_correction_delta: ">0"
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment_qa.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number}]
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
    single_value_title: Forwards-Corrected Stop Times Shipment Count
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
      Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 14
    col: 4
    width: 8
    height: 6
  - title: Backwards-Corrected Stop Times Shipment Count
    name: Backwards-Corrected Stop Times Shipment Count
    model: qa
    explore: insurance
    type: single_value
    fields: [shipment_count]
    filters:
      shipment_qa.stop_correction_attempted: 'Yes'
      shipment_qa.stop_correction_delta: "<0"
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment_qa.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number}]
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
    single_value_title: Backwards-Corrected Stop Times Shipment Count
    defaults_version: 1
    listen:
      Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 14
    col: 12
    width: 8
    height: 6
  - title: Shipment Count
    name: Shipment Count
    model: qa
    explore: insurance
    type: single_value
    fields: [shipment_count]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment_qa.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number}]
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
    series_types: {}
    defaults_version: 1
    listen:
      Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 23
    col: 0
    width: 11
    height: 6
  - title: 'In-Spec vs Out-of-Spec Time by Route '
    name: 'In-Spec vs Out-of-Spec Time by Route '
    model: qa
    explore: insurance
    type: looker_column
    fields: [shipment_qa.route, shipment_count, sum_of_hours_shipment_duration, temp_excursion_insurance_qa.minutes_excursion_duration]
    filters:
      temp_excursion_insurance_qa.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance_qa.exc_stop_date_date: after 2018/01/01
      shipment_qa.id: "-b2480130-caa1-4c5d-a135-f6ebb8165949"
      company.name: ''
    sorts: [out_of_spec_time desc]
    limit: 500
    column_limit: 50
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment_qa.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number},
      {measure: sum_of_hours_shipment_duration, based_on: shipment_qa.hours_shipment_duration,
        expression: '', label: Sum of Hours Shipment Duration, type: sum, _kind_hint: measure,
        _type_hint: number}, {category: table_calculation, expression: "${temp_excursion_insurance_qa.minutes_excursion_duration}/60",
        label: Total Elapsed Excursion Hours, value_format: !!null '', value_format_name: decimal_0,
        _kind_hint: measure, table_calculation: total_elapsed_excursion_hours, _type_hint: number},
      {category: table_calculation, expression: 'if((${total_elapsed_excursion_hours}/${sum_of_hours_shipment_duration})>1,null,${total_elapsed_excursion_hours}/${sum_of_hours_shipment_duration})',
        label: "% Out of Spec Time ", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: out_of_spec_time, _type_hint: number},
      {category: table_calculation, expression: 'if(((${sum_of_hours_shipment_duration}-${total_elapsed_excursion_hours})/${sum_of_hours_shipment_duration})<
          0,null,((${sum_of_hours_shipment_duration}-${total_elapsed_excursion_hours})/${sum_of_hours_shipment_duration}))',
        label: "% In Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: in_spec_time, _type_hint: number}]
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
    y_axes: [{label: '', orientation: left, series: [{axisId: out_of_spec_time, id: out_of_spec_time,
            name: "% Out of Spec Time "}], showLabels: false, showValues: false, maxValue: 1,
        minValue: 0, unpinAxis: false, tickDensity: default, type: linear}, {label: "%\
          \ In and Out of Spec Time", orientation: left, series: [{axisId: in_spec_time,
            id: in_spec_time, name: "% In Spec Time"}], showLabels: true, showValues: true,
        unpinAxis: false, tickDensity: default, type: linear}, {label: !!null '',
        orientation: right, series: [{axisId: shipment_count, id: shipment_count,
            name: Shipment Count}], showLabels: true, showValues: true, unpinAxis: false,
        tickDensity: default, tickDensityCustom: 5, type: linear}]
    series_types:
      shipment_count: line
    series_colors:
      of_in_spec_time: "#17ba61"
      of_out_of_spec_time: "#c72c23"
      out_of_spec_time: "#ff4946"
      in_spec_time: "#1a8a33"
    defaults_version: 1
    hidden_fields: [temp_excursion_insurance_qa.minutes_excursion_duration, total_elapsed_excursion_hours,
      sum_of_hours_shipment_duration]
    listen:
      Company Name: stakeholder_mapping.company_name
      Shipment Arrival Month: shipment_qa.end_date_month
      Route: shipment_qa.route
      Origin: shipment_qa.origin
    row: 84
    col: 0
    width: 24
    height: 12
  filters:
  - name: Company Name
    title: Company Name
    type: field_filter
    default_value: ULTCO
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: qa
    explore: insurance
    listens_to_filters: []
    field: stakeholder_mapping.company_name
  - name: Origin
    title: Origin
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: popover
    model: qa
    explore: insurance
    listens_to_filters: []
    field: shipment_qa.origin
  - name: Shipment Arrival Month
    title: Shipment Arrival Month
    type: field_filter
    default_value: 2022/06/01 to 2022/09/01
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: qa
    explore: insurance
    listens_to_filters: []
    field: shipment_qa.end_date_month
  - name: Route
    title: Route
    type: field_filter
    default_value: "-NULL"
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: qa
    explore: insurance
    listens_to_filters: []
    field: shipment_qa.route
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
    model: qa
    explore: container
    listens_to_filters: []
    field: storage_scoring.recorded_month
