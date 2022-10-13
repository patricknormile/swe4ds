- dashboard: restaurant_depot
  title: Restaurant Depot
  layout: newspaper
  preferred_viewer: dashboards-next
  description: ''
  preferred_slug: vh2TVWher2PN0or1I7SKpE
  elements:
  - title: Shipment Volume by Destination
    name: Shipment Volume by Destination
    model: parsyl
    explore: insurance
    type: looker_funnel
    fields: [shipment_count, shipment.destination]
    sorts: [shipment_count desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number}]
    query_timezone: America/Denver
    leftAxisLabelVisible: false
    leftAxisLabel: ''
    rightAxisLabelVisible: false
    rightAxisLabel: ''
    smoothedBars: false
    orientation: automatic
    labelPosition: left
    percentType: prior
    percentPosition: hidden
    valuePosition: right
    labelColorEnabled: false
    labelColor: "#FFF"
    color_application:
      collection_id: parsyl
      palette_id: parsyl-diverging-0
      options:
        steps: 5
    isStepped: false
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: false
    show_y_axis_labels: true
    show_y_axis_ticks: true
    y_axis_tick_density: default
    y_axis_tick_density_custom: 5
    show_x_axis_label: true
    x_axis_label: Company Name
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
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting: [{type: equal to, value: !!null '', background_color: "#26ADF0",
        font_color: !!null '', color_application: {collection_id: parsyl, palette_id: parsyl-sequential-0},
        bold: false, italic: false, strikethrough: false, fields: !!null ''}]
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    defaults_version: 1
    show_null_points: true
    interpolation: linear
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
    value_labels: legend
    label_type: labPer
    up_color: false
    down_color: false
    total_color: false
    listen:
      Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 56
    col: 0
    width: 19
    height: 18
  - title: Avg Shipment Duration
    name: Avg Shipment Duration
    model: parsyl
    explore: insurance
    type: single_value
    fields: [shipment.duration_days_measure]
    filters:
      shipment.end_date_date: after 2018/01/01
      shipment.start_date_date: after 2018/01/01
    limit: 500
    dynamic_fields: [{category: table_calculation, expression: "${shipment.duration_days_measure}*24",
        label: Avg Shipment Duration (hours), value_format: !!null '', value_format_name: decimal_2,
        _kind_hint: measure, table_calculation: avg_shipment_duration_hours, _type_hint: number}]
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Average Shipment Duration (Hours)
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
    hidden_fields: [shipment.duration_days_measure]
    listen:
      Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 7
    col: 10
    width: 9
    height: 7
  - title: Shipment Count
    name: Shipment Count
    model: parsyl
    explore: insurance
    type: single_value
    fields: [count_of_id]
    limit: 500
    dynamic_fields: [{measure: count_of_id, based_on: shipment.id, expression: '',
        label: Count of ID, type: count_distinct, _kind_hint: measure, _type_hint: number}]
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Shipment Count (w/available data)
    defaults_version: 1
    listen:
      Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 7
    col: 0
    width: 10
    height: 7
  - title: Time Above/Below Spec - Average Per Shipment
    name: Time Above/Below Spec - Average Per Shipment
    model: parsyl
    explore: insurance
    type: looker_pie
    fields: [temp_excursion_insurance.avg_elapsed_exc_min, temp_excursion_insurance.polarity_string,
      shipment_count]
    filters:
      shipment.id: "-NULL"
      temp_excursion_insurance.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance.exc_stop_date_date: after 2018/01/01
      temp_excursion_insurance.polarity_string: "-NULL"
    sorts: [shipment_count desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: 'round(${temp_excursion_insurance.avg_elapsed_exc_min}/${shipment_count},3)',
        label: Average Elapsed Excursion Minutes per Shipment, value_format: !!null '',
        value_format_name: !!null '', _kind_hint: measure, table_calculation: average_elapsed_excursion_minutes_per_shipment,
        _type_hint: number, is_disabled: true}, {category: table_calculation, expression: "${temp_excursion_insurance.avg_elapsed_exc_min}/60",
        label: 'Avg Elapsed Excursion Hours ', value_format: !!null '', value_format_name: decimal_2,
        _kind_hint: measure, table_calculation: avg_elapsed_excursion_hours, _type_hint: number}]
    value_labels: legend
    label_type: labPer
    series_colors:
      temp_excursion_insurance.avg_elapsed_exc_min: "#013553"
      average_elapsed_excursion_minutes_per_shipment: "#0C6189"
      above: "#f01218"
      below: "#26ADF0"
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
    hidden_fields: [shipment_count, temp_excursion_insurance.avg_elapsed_exc_min]
    hidden_points_if_no: []
    show_null_points: true
    interpolation: linear
    listen:
      Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 26
    col: 10
    width: 9
    height: 7
  - title: Median Journey Time by Destination (hours)
    name: Median Journey Time by Destination (hours)
    model: parsyl
    explore: insurance
    type: marketplace_viz_packed_bubble::packed_bubble-marketplace
    fields: [shipment.med_duration, shipment.destination, shipment.duration_days_measure]
    sorts: [shipment.med_duration desc]
    limit: 500
    dynamic_fields: [{measure: median_of_hours_shipment_duration, based_on: shipment.hours_shipment_duration,
        expression: '', label: Median of Hours Shipment Duration, type: median, _kind_hint: measure,
        _type_hint: number}, {category: table_calculation, expression: 'round(${shipment.med_duration}*24,2)',
        label: Median Duration in Hours, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: median_duration_in_hours, _type_hint: number}]
    query_timezone: America/Denver
    hidden_fields: [shipment.med_duration]
    hidden_points_if_no: []
    series_labels: {}
    show_view_names: false
    color_by_type: gradient
    toColor: ["#26ADF0", "#FED774", "#0C6189", "#013553", "#EFF9FE", "#83565A"]
    value_labels: true
    value_titles: true
    font_size_value: '12'
    font_size_label: '10'
    size_by: median_duration_in_hours
    color_by: shipment.duration_days_measure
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
    listen:
      Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 78
    col: 0
    width: 19
    height: 14
  - name: ''
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Journey Time"
    row: 74
    col: 0
    width: 24
    height: 4
  - name: " (2)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Statement of Purpose\n\n###This dashboard is intended to provide\
      \ summary & quality data surrounding Restaurant Depot's Western Region shipments\
      \ that Parsyl has monitored, and to demonstrate Parsyl's value-add in terms\
      \ of data coverage and insights. "
    row: 0
    col: 0
    width: 24
    height: 4
  - name: " (3)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Average Alarms per Shipment"
    row: 92
    col: 0
    width: 24
    height: 4
  - name: " (4)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Time Outside of Thresholds (Time Above/Below Spec, also referred\
      \ to as Hot and Cold Excursions)"
    row: 114
    col: 0
    width: 24
    height: 6
  - title: Average Time out of Spec per Shipment (Hours)
    name: Average Time out of Spec per Shipment (Hours)
    model: parsyl
    explore: insurance
    type: single_value
    fields: [temp_excursion_insurance.avg_elapsed_exc_min]
    filters:
      shipment.id: "-NULL"
      temp_excursion_insurance.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance.exc_stop_date_date: after 2018/01/01
      temp_excursion_insurance.polarity_string: "-NULL"
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Alarm Count, based_on: temp_excursion_insurance.exc_id,
        _kind_hint: measure, measure: alarm_count, type: count_distinct, _type_hint: number},
      {category: measure, expression: '', label: Shipment Count, based_on: shipment.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: 'round(${alarm_count}/${shipment_count},3)',
        label: Alarms per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: alarms_per_shipment, _type_hint: number,
        is_disabled: true}, {category: table_calculation, expression: "${temp_excursion_insurance.avg_elapsed_exc_min}/60",
        label: 'Average Excursion Hours per Shipment ', value_format: !!null '', value_format_name: decimal_2,
        _kind_hint: measure, table_calculation: average_excursion_hours_per_shipment,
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
    color_application:
      collection_id: parsyl
      palette_id: parsyl-categorical-0
      options:
        steps: 5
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
    font_size: '12'
    series_types: {}
    point_style: circle
    series_colors: {}
    show_value_labels: false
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
    hidden_fields: [temp_excursion_insurance.avg_elapsed_exc_min]
    interpolation: linear
    listen:
      Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 26
    col: 0
    width: 10
    height: 7
  - name: " (5)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Percentage of Shipments with At Least One Alarm\n\n####Lower alarm\
      \ percentages may be considered to be higher performing. "
    row: 168
    col: 0
    width: 24
    height: 3
  - title: Top 5 Trailers by Shipment Volume
    name: Top 5 Trailers by Shipment Volume
    model: parsyl
    explore: insurance
    type: looker_funnel
    fields: [restaurant_depot_shipments.name_cleaned, count_of_id]
    filters:
      restaurant_depot_shipments.name_cleaned: "%trailer23287%,%trailer22694%,%trailer24141%,%trailer25229%,%trailer24916%"
    sorts: [count_of_id desc]
    limit: 500
    dynamic_fields: [{measure: count_of_id, based_on: shipment.id, expression: '',
        label: Count of ID, type: count_distinct, _kind_hint: measure, _type_hint: number}]
    query_timezone: America/Denver
    leftAxisLabelVisible: false
    leftAxisLabel: ''
    rightAxisLabelVisible: false
    rightAxisLabel: ''
    smoothedBars: false
    orientation: automatic
    labelPosition: left
    percentType: total
    percentPosition: hidden
    valuePosition: right
    labelColorEnabled: false
    labelColor: "#FFF"
    color_application:
      collection_id: parsyl
      palette_id: parsyl-diverging-0
      options:
        steps: 5
    isStepped: false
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
    y_axes: [{label: Shipment Count, orientation: left, series: [{axisId: count_of_id,
            id: count_of_id, name: Count of ID}], showLabels: true, showValues: true,
        unpinAxis: false, tickDensity: default, tickDensityCustom: 5, type: linear}]
    x_axis_label: Trailer Name
    defaults_version: 1
    series_types: {}
    hidden_fields: []
    hidden_points_if_no: []
    series_labels: {}
    listen:
      Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 204
    col: 0
    width: 19
    height: 13
  - name: " (6)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Trailer-Based Analysis\n\n####5 of Restaurant Depot's trailers that\
      \ Parsyl has monitored account for just under 10% of their total shipments,\
      \ and have monitored at least 15 shipments each. \n\n####This section provides\
      \ a comparative performance analysis on those trailers. "
    row: 200
    col: 0
    width: 24
    height: 4
  - title: Proportion of Excursion Minutes per Shipment Above Spec vs Below Spec by
      Trailer
    name: Proportion of Excursion Minutes per Shipment Above Spec vs Below Spec by
      Trailer
    model: parsyl
    explore: insurance
    type: looker_column
    fields: [restaurant_depot_shipments.name_cleaned, temp_excursion_insurance.avg_elapsed_exc_min,
      temp_excursion_insurance.polarity_string]
    pivots: [temp_excursion_insurance.polarity_string]
    filters:
      restaurant_depot_shipments.name_cleaned: "%trailer23287%,%trailer22694%,%trailer24141%,%trailer25229%,%trailer24916%"
      temp_excursion_insurance.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance.exc_stop_date_date: after 2018/01/01
      temp_excursion_insurance.polarity_string: "-NULL"
    sorts: [temp_excursion_insurance.polarity_string, temp_excursion_insurance.avg_elapsed_exc_min
        desc 0]
    limit: 500
    dynamic_fields: [{category: table_calculation, expression: 'round(${temp_excursion_insurance.avg_elapsed_exc_min}/${shipment_count},2)',
        label: Excursion Minutes per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: excursion_minutes_per_shipment, _type_hint: number,
        is_disabled: true}, {category: measure, expression: '', label: Shipment Count,
        based_on: shipment.id, _kind_hint: measure, measure: shipment_count, type: count_distinct,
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
    point_style: circle
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    y_axes: [{label: Excursion Minutes per Shipment, orientation: left, series: [
          {axisId: above - excursion_minutes_per_shipment, id: above - excursion_minutes_per_shipment,
            name: Hot Excursions}, {axisId: below - excursion_minutes_per_shipment,
            id: below - excursion_minutes_per_shipment, name: Cold Excursions}], showLabels: true,
        showValues: true, unpinAxis: false, tickDensity: default, tickDensityCustom: 5,
        type: linear}]
    x_axis_label: Trailer Name
    size_by_field: excursion_minutes_per_shipment
    font_size: '12'
    series_types: {}
    series_colors:
      above - excursion_minutes_per_shipment: "#f01218"
      below - excursion_minutes_per_shipment: "#26ADF0"
      above - temp_excursion_insurance.avg_elapsed_exc_min: "#f01218"
      below - temp_excursion_insurance.avg_elapsed_exc_min: "#26ADF0"
    series_labels:
      above - excursion_minutes_per_shipment: Hot Excursions
      below - excursion_minutes_per_shipment: Cold Excursions
      above - temp_excursion_insurance.avg_elapsed_exc_min: Hot Excursions
      below - temp_excursion_insurance.avg_elapsed_exc_min: Cold Excursions
    show_null_points: true
    defaults_version: 1
    hidden_fields:
    value_labels: legend
    label_type: labPer
    listen:
      Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 226
    col: 0
    width: 19
    height: 10
  - title: 'Alarms per Shipment by Trailer '
    name: 'Alarms per Shipment by Trailer '
    model: parsyl
    explore: insurance
    type: looker_column
    fields: [shipment_count, alarm_count, restaurant_depot_shipments.name_cleaned]
    filters:
      restaurant_depot_shipments.name_cleaned: "%trailer23287%,%trailer22694%,%trailer24141%,%trailer25229%,%trailer24916%"
      temp_excursion_insurance.polarity_string: "-NULL"
      temp_excursion_insurance.severity: '2'
    sorts: [alarms_per_shipment_1 desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: 'round(${temp_excursion_insurance.avg_elapsed_exc_min}/${shipment_count},2)',
        label: Excursion Minutes per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: excursion_minutes_per_shipment, _type_hint: number,
        is_disabled: true}, {category: measure, expression: '', label: Alarm Count,
        based_on: temp_excursion_insurance.exc_id, _kind_hint: measure, measure: alarm_count,
        type: count_distinct, _type_hint: number}, {category: table_calculation, expression: "${alarm_count}/${shipment_count}",
        label: Alarms per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: alarms_per_shipment, _type_hint: number,
        is_disabled: true}, {category: table_calculation, expression: 'round(${alarm_count}/${shipment_count},2)',
        label: Alarms per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: alarms_per_shipment_1, _type_hint: number}]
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
    point_style: circle
    show_value_labels: true
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    color_application:
      collection_id: parsyl
      palette_id: parsyl-diverging-0
      options:
        steps: 5
    y_axes: [{label: Alarms per Shipment, orientation: bottom, series: [{axisId: alarms_per_shipment,
            id: alarms_per_shipment, name: Alarms per Shipment}], showLabels: true,
        showValues: true, unpinAxis: false, tickDensity: default, tickDensityCustom: 5,
        type: linear}]
    x_axis_label: Trailer Name
    size_by_field: excursion_minutes_per_shipment
    font_size: '12'
    series_types: {}
    series_labels:
      above - excursion_minutes_per_shipment: above spec
      below - excursion_minutes_per_shipment: below spec
    label_color: [blue]
    show_null_points: true
    defaults_version: 1
    hidden_fields: [shipment_count, alarm_count]
    value_labels: legend
    label_type: labPer
    interpolation: linear
    up_color: false
    down_color: false
    total_color: false
    hidden_points_if_no: []
    listen:
      Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 217
    col: 0
    width: 19
    height: 9
  - name: " (7)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Shipment Volume"
    row: 36
    col: 0
    width: 24
    height: 4
  - name: " (8)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Overall Performance Indicators"
    row: 4
    col: 0
    width: 23
    height: 3
  - title: Monthly Shipment Volume
    name: Monthly Shipment Volume
    model: parsyl
    explore: insurance
    type: looker_line
    fields: [shipment.end_date_month, shipment_count]
    fill_fields: [shipment.end_date_month]
    sorts: [shipment.end_date_month desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment.id,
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
    show_value_labels: true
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
      Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 40
    col: 0
    width: 19
    height: 14
  - name: " (9)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Arrival Time Analysis \n\n####Arrival times have been adjusted to\
      \ reflect Central Daylight Time, the time zone in which all RD shipments leaving\
      \ from Houston arrive. \n\n####Through a typical 9-5 workday, alarms per shipment\
      \ peak at 2 pm arrival times, and are at their lowest at the 4 pm arrival window.\
      \ Outside of the 9-5 window, alarms per shipment peak at 11 pm arrival times,\
      \ and are at their lowest at arrivals in the midnight hour."
    row: 151
    col: 0
    width: 24
    height: 5
  - name: Alarms per Shipment by Destination
    title: Alarms per Shipment by Destination
    merged_queries:
    - model: parsyl
      explore: insurance
      type: looker_scatter
      fields: [shipment.destination, alarm_count]
      filters:
        temp_excursion_insurance.severity: '2'
      sorts: [alarm_count desc]
      limit: 500
      column_limit: 50
      dynamic_fields: [{category: measure, expression: '', label: Alarm Count, based_on: temp_excursion_insurance.exc_id,
          _kind_hint: measure, measure: alarm_count, type: count_distinct, _type_hint: number}]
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
      point_style: circle
      show_value_labels: false
      label_density: 25
      x_axis_scale: auto
      y_axis_combined: true
      show_null_points: true
      color_application:
        collection_id: parsyl
        palette_id: parsyl-categorical-0
        options:
          steps: 5
      y_axes: [{label: '', orientation: left, series: [{axisId: count_of_exc_id, id: count_of_exc_id,
              name: Count of Exc ID}], showLabels: true, showValues: true, unpinAxis: false,
          tickDensity: default, tickDensityCustom: 5, type: linear}]
      x_axis_label: ''
      size_by_field: alarms_per_shipment
      series_types: {}
      series_colors:
        alarms_per_shipment: "#0C6189"
      ordering: none
      show_null_labels: false
      show_totals_labels: false
      show_silhouette: false
      totals_color: "#808080"
      defaults_version: 1
      hidden_fields: []
    - model: parsyl
      explore: insurance
      type: table
      fields: [shipment.destination, shipment_count]
      sorts: [shipment_count desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count,
          based_on: shipment.id, _kind_hint: measure, measure: shipment_count, type: count_distinct,
          _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment.destination
        source_field_name: shipment.destination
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
    series_colors:
      alarms_per_shipment: "#0C6189"
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    show_null_points: true
    hidden_fields: [alarm_count, shipment_count]
    type: looker_scatter
    sorts: [alarms_per_shipment desc]
    dynamic_fields: [{category: table_calculation, expression: 'round(${alarm_count}/${shipment_count},2)',
        label: Alarms per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: alarms_per_shipment, _type_hint: number}]
    listen:
    - Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    - Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 96
    col: 0
    width: 19
    height: 11
  - name: Alarm % by Arrival Month
    title: Alarm % by Arrival Month
    merged_queries:
    - model: parsyl
      explore: insurance
      type: looker_grid
      fields: [shipment_count_had_an_alarm, shipment.end_date_month]
      fill_fields: [shipment.end_date_month]
      filters:
        temp_excursion_insurance.severity: '2'
      sorts: [shipment_count_had_an_alarm desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (had
            an alarm), based_on: shipment.id, _kind_hint: measure, measure: shipment_count_had_an_alarm,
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
    - model: parsyl
      explore: insurance
      type: table
      fields: [shipment_count_overall, shipment.end_date_month]
      fill_fields: [shipment.end_date_month]
      sorts: [shipment.end_date_month desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (Overall),
          based_on: shipment.id, _kind_hint: measure, measure: shipment_count_overall,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment.end_date_month
        source_field_name: shipment.end_date_month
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
    type: looker_line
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
    - Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    - Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 171
    col: 0
    width: 19
    height: 11
  - name: Alarms per Shipment this Month
    title: Alarms per Shipment this Month
    merged_queries:
    - model: parsyl
      explore: insurance
      type: looker_scatter
      fields: [alarm_count, shipment.end_date_month]
      fill_fields: [shipment.end_date_month]
      filters:
        temp_excursion_insurance.severity: '2'
        shipment.end_date_month: 2 months
      sorts: [alarm_count desc]
      limit: 500
      column_limit: 50
      dynamic_fields: [{category: measure, expression: '', label: Alarm Count, based_on: temp_excursion_insurance.exc_id,
          _kind_hint: measure, measure: alarm_count, type: count_distinct, _type_hint: number}]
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
      point_style: circle
      show_value_labels: false
      label_density: 25
      x_axis_scale: auto
      y_axis_combined: true
      show_null_points: true
      color_application:
        collection_id: parsyl
        palette_id: parsyl-categorical-0
        options:
          steps: 5
      y_axes: [{label: '', orientation: left, series: [{axisId: count_of_exc_id, id: count_of_exc_id,
              name: Count of Exc ID}], showLabels: true, showValues: true, unpinAxis: false,
          tickDensity: default, tickDensityCustom: 5, type: linear}]
      x_axis_label: ''
      size_by_field: alarms_per_shipment
      series_types: {}
      series_colors:
        alarms_per_shipment: "#0C6189"
      ordering: none
      show_null_labels: false
      show_totals_labels: false
      show_silhouette: false
      totals_color: "#808080"
      defaults_version: 1
      hidden_fields: []
    - model: parsyl
      explore: insurance
      type: table
      fields: [shipment_count, shipment.end_date_month]
      fill_fields: [shipment.end_date_month]
      filters:
        shipment.end_date_month: 2 months
      sorts: [shipment_count desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count,
          based_on: shipment.id, _kind_hint: measure, measure: shipment_count, type: count_distinct,
          _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment.end_date_month
        source_field_name: shipment.end_date_month
    custom_color_enabled: true
    show_single_value_title: true
    single_value_title: Alarms per Shipment This Month
    show_comparison: true
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    comparison_label: Alarms per Shipment Last Month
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
    series_colors:
      alarms_per_shipment: "#0C6189"
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    show_null_points: true
    hidden_fields: [alarm_count, shipment_count, shipment.end_date_month]
    type: single_value
    sorts: [alarms_per_shipment desc]
    dynamic_fields: [{category: table_calculation, expression: 'round(${alarm_count}/${shipment_count},2)',
        label: Alarms per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: alarms_per_shipment, _type_hint: number}]
    listen:
    - Destination: shipment.destination
      Company Name: company.name
    - Destination: shipment.destination
      Company Name: company.name
    row: 21
    col: 0
    width: 19
    height: 5
  - name: Percentage of Shipments with At Least one Alarm this Month
    title: Percentage of Shipments with At Least one Alarm this Month
    merged_queries:
    - model: parsyl
      explore: insurance
      type: looker_grid
      fields: [shipment_count_had_an_alarm, shipment.end_date_month]
      fill_fields: [shipment.end_date_month]
      filters:
        temp_excursion_insurance.severity: '2'
        shipment.end_date_month: 1 months
      sorts: [shipment_count_had_an_alarm desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (had
            an alarm), based_on: shipment.id, _kind_hint: measure, measure: shipment_count_had_an_alarm,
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
    - model: parsyl
      explore: insurance
      type: table
      fields: [shipment_count_overall, shipment.end_date_month]
      fill_fields: [shipment.end_date_month]
      filters:
        shipment.end_date_month: 1 months
      sorts: [shipment.end_date_month desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (Overall),
          based_on: shipment.id, _kind_hint: measure, measure: shipment_count_overall,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment.end_date_month
        source_field_name: shipment.end_date_month
    custom_color_enabled: true
    show_single_value_title: true
    single_value_title: "% of Shipments with At Least One Alarm Last Month"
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
        label: Percent of Shipments With an Alarm, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: percent_of_shipments_with_an_alarm,
        _type_hint: number}, {category: table_calculation, expression: '1-${percent_of_shipments_with_an_alarm}',
        label: Percent of Shipments with No Alarm, value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: percent_of_shipments_with_no_alarm,
        _type_hint: number}]
    listen:
    - Destination: shipment.destination
      Company Name: company.name
    - Destination: shipment.destination
      Company Name: company.name
    row: 14
    col: 0
    width: 19
    height: 7
  - title: "% of In-Spec vs Out-Of-Spec Time by Destination"
    name: "% of In-Spec vs Out-Of-Spec Time by Destination"
    model: parsyl
    explore: insurance
    type: looker_column
    fields: [shipment.destination, temp_excursion_insurance.avg_elapsed_exc_min, shipment.duration_days_measure,
      shipment_count, total_monitoring_time_minutes_not_based_on_shipment_duration,
      sum_of_elapsed_exc_min_2]
    filters:
      temp_excursion_insurance.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance.exc_stop_date_date: after 2018/01/01
      temp_excursion_insurance.polarity_string: "-NULL"
      device_temp_recording_runs.minutes_duration: ">0"
      shipment_count: ">1"
    sorts: [of_in_spec_time desc]
    limit: 500
    dynamic_fields: [{category: table_calculation, expression: 'if((${sum_of_elapsed_exc_min_2}/${total_monitoring_time_minutes_not_based_on_shipment_duration})>1,null,${sum_of_elapsed_exc_min_2}/${total_monitoring_time_minutes_not_based_on_shipment_duration})',
        label: "% of Out-of-Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: of_out_of_spec_time_1, _type_hint: number},
      {category: table_calculation, expression: '1-${of_out_of_spec_time_1}', label: "%\
          \ Of In-Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: of_in_spec_time, _type_hint: number},
      {category: table_calculation, expression: 'if(${of_in_spec_time} > 0, ${shipment_count},
          null)', label: 'Shipment Count ', value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: shipment_count_1, _type_hint: number},
      {category: measure, expression: '', label: Shipment Count, based_on: shipment.id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number},
      {category: measure, expression: '', label: Total Monitoring Time (Minutes) (not
          based on shipment duration), based_on: device_temp_recording_runs.minutes_duration,
        _kind_hint: measure, measure: total_monitoring_time_minutes_not_based_on_shipment_duration,
        type: sum, _type_hint: number}, {measure: sum_of_elapsed_exc_min_2, based_on: temp_excursion_insurance.elapsed_exc_min,
        expression: '', label: Sum of Elapsed Exc Min, type: sum, _kind_hint: measure,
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
    stacking: ''
    limit_displayed_rows: false
    legend_position: center
    point_style: circle
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    y_axes: [{label: '', orientation: left, series: [{axisId: of_out_of_spec_time_1,
            id: of_out_of_spec_time_1, name: "% of Out-of-Spec Time"}, {axisId: of_in_spec_time,
            id: of_in_spec_time, name: "% In-Spec Time"}], showLabels: true, showValues: true,
        unpinAxis: false, tickDensity: default, tickDensityCustom: 5, type: linear},
      {label: '', orientation: right, series: [{axisId: shipment_count_1, id: shipment_count_1,
            name: 'Shipment Count '}], showLabels: true, showValues: true, unpinAxis: false,
        tickDensity: default, type: linear}]
    hidden_series: []
    font_size: '12'
    series_types:
      shipment_count: line
      shipment_count_1: line
    series_colors:
      of_in_spec_time: "#58cf7e"
      of_out_of_spec_time: "#cc0d14"
      of_out_of_spec_time_1: "#ff524c"
    series_labels:
      of_in_spec_time: "% In-Spec Time"
      of_out_of_spec_time: "% Out-Of-Spec Time"
    hidden_fields: [temp_excursion_insurance.avg_elapsed_exc_min, shipment.duration_days_measure,
      total_monitoring_time_minutes_1, total_monitoring_time_minutes_not_based_on_shipment_duration,
      sum_of_elapsed_exc_min_2, shipment_count]
    defaults_version: 1
    show_null_points: true
    interpolation: linear
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    up_color: false
    down_color: false
    total_color: false
    listen:
      Destination: shipment.destination
      Company Name: company.name
    row: 120
    col: 0
    width: 19
    height: 13
  - title: Hot Excursions vs Cold Excursions by Destination
    name: Hot Excursions vs Cold Excursions by Destination
    model: parsyl
    explore: insurance
    type: looker_column
    fields: [shipment.destination, temp_excursion_insurance.avg_elapsed_exc_min, shipment.duration_days_measure,
      temp_excursion_insurance.polarity_string]
    pivots: [temp_excursion_insurance.polarity_string]
    filters:
      temp_excursion_insurance.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance.exc_stop_date_date: after 2018/01/01
      temp_excursion_insurance.polarity_string: "-NULL"
    sorts: [temp_excursion_insurance.polarity_string, excursion_hours desc 0]
    limit: 500
    dynamic_fields: [{category: table_calculation, expression: 'round(${shipment.duration_days_measure}*1440,2)',
        label: Total Monitoring Time (minutes), value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: total_monitoring_time_minutes_1, _type_hint: number},
      {category: table_calculation, expression: "(${total_monitoring_time_minutes_1}-${temp_excursion_insurance.avg_elapsed_exc_min})/${total_monitoring_time_minutes_1}",
        label: "% Of In-Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: of_in_spec_time, _type_hint: number},
      {category: table_calculation, expression: "${temp_excursion_insurance.avg_elapsed_exc_min}/${total_monitoring_time_minutes_1}",
        label: "% of Out-of-Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: of_out_of_spec_time, _type_hint: number},
      {category: table_calculation, expression: "${temp_excursion_insurance.avg_elapsed_exc_min}/60",
        label: Excursion Hours, value_format: !!null '', value_format_name: decimal_2,
        _kind_hint: measure, table_calculation: excursion_hours, _type_hint: number},
      {measure: sum_of_elapsed_exc_min, based_on: temp_excursion_insurance.elapsed_exc_min,
        expression: '', label: Sum of Elapsed Exc Min, type: sum, _kind_hint: measure,
        _type_hint: number}, {category: measure, expression: '', label: Count of Temp
          Points, based_on: device_data.temperature, _kind_hint: measure, measure: count_of_temp_points,
        type: count_distinct, _type_hint: number}, {category: measure, expression: '',
        label: Shipment Count, based_on: shipment.id, _kind_hint: measure, measure: shipment_count,
        type: count_distinct, _type_hint: number}, {measure: count_of_id, based_on: insurance.id,
        expression: '', label: Count of ID, type: count_distinct, _kind_hint: measure,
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
    y_axes: [{label: Hours, orientation: left, series: [{axisId: above - excursion_hours,
            id: above - excursion_hours, name: Hot Excursions}, {axisId: below - excursion_hours,
            id: below - excursion_hours, name: Cold Excursions}], showLabels: true,
        showValues: true, unpinAxis: false, tickDensity: default, tickDensityCustom: 5,
        type: linear}]
    x_axis_label: Destination
    font_size: '12'
    series_types: {}
    series_colors:
      of_in_spec_time: "#24f05b"
      of_out_of_spec_time: "#ff4539"
      above - temp_excursion_insurance.avg_elapsed_exc_min: "#f02121"
      below - temp_excursion_insurance.avg_elapsed_exc_min: "#26ADF0"
      above - excursion_hours: "#f01218"
      below - excursion_hours: "#26ADF0"
    series_labels:
      above - temp_excursion_insurance.avg_elapsed_exc_min: Heat Alarms
      below - temp_excursion_insurance.avg_elapsed_exc_min: Cold Alarms
      above - excursion_hours: Hot Excursions
      below - excursion_hours: Cold Excursions
    hidden_fields: [shipment.duration_days_measure, total_monitoring_time_minutes_1,
      of_in_spec_time, of_out_of_spec_time, temp_excursion_insurance.avg_elapsed_exc_min]
    defaults_version: 1
    show_null_points: true
    interpolation: linear
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    up_color: false
    down_color: false
    total_color: false
    listen:
      Destination: shipment.destination
      Company Name: company.name
    row: 137
    col: 0
    width: 19
    height: 14
  - title: "% of In-Spec vs Out-Of-Spec Time by Trailer"
    name: "% of In-Spec vs Out-Of-Spec Time by Trailer"
    model: parsyl
    explore: insurance
    type: looker_column
    fields: [restaurant_depot_shipments.name_cleaned, temp_excursion_insurance.avg_elapsed_exc_min,
      shipment.duration_days_measure, shipment_count]
    filters:
      company.name: Restaurant Depot - Western Region
      restaurant_depot_shipments.name_cleaned: "%trailer23287%,%trailer22694%,%trailer24141%,%trailer25229%,%trailer24916%"
      shipment.end_date_month: 4 months
      temp_excursion_insurance.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance.exc_stop_date_date: after 2018/01/01
    sorts: [in_spec_time desc]
    limit: 500
    column_limit: 50
    dynamic_fields: [{category: table_calculation, expression: 'round(${temp_excursion_insurance.avg_elapsed_exc_min}/${shipment_count},2)',
        label: Excursion Minutes per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: excursion_minutes_per_shipment, _type_hint: number,
        is_disabled: true}, {category: measure, expression: '', label: Shipment Count,
        based_on: shipment.id, _kind_hint: measure, measure: shipment_count, type: count_distinct,
        _type_hint: number}, {category: table_calculation, expression: "${shipment.duration_days_measure}*1440",
        label: Total Monitoring Time (Minutes), value_format: !!null '', value_format_name: decimal_2,
        _kind_hint: measure, table_calculation: total_monitoring_time_minutes, _type_hint: number},
      {category: table_calculation, expression: "${temp_excursion_insurance.avg_elapsed_exc_min}/${total_monitoring_time_minutes}",
        label: "% Out of Spec Time", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: out_of_spec_time, _type_hint: number},
      {category: table_calculation, expression: "(${total_monitoring_time_minutes}-${temp_excursion_insurance.avg_elapsed_exc_min})/${total_monitoring_time_minutes}",
        label: "% In-Spec Time", value_format: !!null '', value_format_name: percent_2,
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
    point_style: circle
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    y_axes: [{label: "% Time in or Out of Spec", orientation: left, series: [{axisId: out_of_spec_time,
            id: out_of_spec_time, name: "% Out of Spec Time"}, {axisId: in_spec_time,
            id: in_spec_time, name: "% In-Spec Time"}], showLabels: true, showValues: true,
        unpinAxis: false, tickDensity: default, tickDensityCustom: 5, type: linear},
      {label: !!null '', orientation: right, series: [{axisId: shipment_count, id: shipment_count,
            name: Shipment Count}], showLabels: true, showValues: true, unpinAxis: false,
        tickDensity: default, tickDensityCustom: 5, type: linear}]
    x_axis_label: Trailer Name
    size_by_field: excursion_minutes_per_shipment
    font_size: '12'
    series_types:
      shipment_count: line
    series_colors:
      above - excursion_minutes_per_shipment: "#f01218"
      below - excursion_minutes_per_shipment: "#26ADF0"
      in_spec_time: "#58cf7e"
      out_of_spec_time: "#cc0d14"
    series_labels:
      above - excursion_minutes_per_shipment: Hot Excursions
      below - excursion_minutes_per_shipment: Cold Excursions
      out_of_spec_time: "% Out-Of-Spec Time"
      in_spec_time: "% In-Spec Time"
    show_null_points: true
    defaults_version: 1
    hidden_fields: [temp_excursion_insurance.avg_elapsed_exc_min, shipment.duration_days_measure,
      total_monitoring_time_minutes]
    value_labels: legend
    label_type: labPer
    listen:
      Destination: shipment.destination
    row: 236
    col: 0
    width: 19
    height: 11
  - name: 'Alarms per Shipment by CDT Arrival Hour '
    title: 'Alarms per Shipment by CDT Arrival Hour '
    merged_queries:
    - model: parsyl
      explore: insurance
      type: looker_scatter
      fields: [alarm_count, shipment.cdt_arrival_hour]
      filters:
        temp_excursion_insurance.severity: '2'
      sorts: [alarm_count desc]
      limit: 500
      column_limit: 50
      dynamic_fields: [{category: measure, expression: '', label: Alarm Count, based_on: temp_excursion_insurance.exc_id,
          _kind_hint: measure, measure: alarm_count, type: count_distinct, _type_hint: number}]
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
      point_style: circle
      show_value_labels: false
      label_density: 25
      x_axis_scale: auto
      y_axis_combined: true
      show_null_points: true
      color_application:
        collection_id: parsyl
        palette_id: parsyl-categorical-0
        options:
          steps: 5
      y_axes: [{label: '', orientation: left, series: [{axisId: count_of_exc_id, id: count_of_exc_id,
              name: Count of Exc ID}], showLabels: true, showValues: true, unpinAxis: false,
          tickDensity: default, tickDensityCustom: 5, type: linear}]
      x_axis_label: ''
      size_by_field: alarms_per_shipment
      series_types: {}
      series_colors:
        alarms_per_shipment: "#0C6189"
      ordering: none
      show_null_labels: false
      show_totals_labels: false
      show_silhouette: false
      totals_color: "#808080"
      defaults_version: 1
      hidden_fields: []
    - model: parsyl
      explore: insurance
      type: table
      fields: [shipment_count, shipment.cdt_arrival_hour]
      sorts: [shipment_count desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count,
          based_on: shipment.id, _kind_hint: measure, measure: shipment_count, type: count_distinct,
          _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment.cdt_arrival_hour
        source_field_name: shipment.cdt_arrival_hour
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: false
    show_y_axis_labels: true
    show_y_axis_ticks: true
    y_axis_tick_density: default
    y_axis_tick_density_custom: 5
    show_x_axis_label: true
    x_axis_label: Shipment Arrival Hour (Central Daylight Time)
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
    font_size: '15'
    series_types:
      alarms_per_shipment: line
    point_style: circle
    series_colors:
      alarms_per_shipment: "#0C6189"
    show_value_labels: false
    label_density: 25
    label_color: ["#FCD8"]
    x_axis_scale: auto
    y_axis_combined: true
    show_null_points: true
    hidden_fields: [alarm_count, shipment_count]
    type: looker_scatter
    sorts: [alarms_per_shipment desc]
    dynamic_fields: [{category: table_calculation, expression: 'round(${alarm_count}/${shipment_count},2)',
        label: Alarms per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: alarms_per_shipment, _type_hint: number}]
    listen:
    - Destination: shipment.destination
      Company Name: company.name
    - Destination: shipment.destination
      Company Name: company.name
    row: 156
    col: 0
    width: 19
    height: 12
  - name: " (10)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 33
    col: 0
    width: 20
    height: 3
  - name: " (11)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 54
    col: 0
    width: 19
    height: 2
  - name: " (12)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 107
    col: 0
    width: 24
    height: 7
  - name: " (13)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 133
    col: 0
    width: 24
    height: 4
  - name: " (14)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "\n"
    row: 182
    col: 0
    width: 23
    height: 6
  - name: "% Shipments with At Least One Alarm by Destination"
    title: "% Shipments with At Least One Alarm by Destination"
    merged_queries:
    - model: parsyl
      explore: insurance
      type: looker_grid
      fields: [shipment.destination, shipment_count_had_an_alarm]
      filters:
        temp_excursion_insurance.severity: '2'
      sorts: [shipment_count_had_an_alarm desc]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (had
            an alarm), based_on: shipment.id, _kind_hint: measure, measure: shipment_count_had_an_alarm,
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
    - model: parsyl
      explore: insurance
      type: table
      fields: [shipment_count_overall, shipment.destination]
      sorts: [shipment.destination]
      limit: 500
      dynamic_fields: [{category: measure, expression: '', label: Shipment Count (Overall),
          based_on: shipment.id, _kind_hint: measure, measure: shipment_count_overall,
          type: count_distinct, _type_hint: number}]
      query_timezone: America/Denver
      join_fields:
      - field_name: shipment.destination
        source_field_name: shipment.destination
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
    font_size: '50'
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
    show_null_points: false
    interpolation: linear
    type: looker_bar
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
    - Destination: shipment.destination
      Company Name: company.name
    - Destination: shipment.destination
      Company Name: company.name
    row: 188
    col: 0
    width: 19
    height: 12
  - title: Shipment Alarms by Segment and Destination
    name: Shipment Alarms by Segment and Destination
    model: parsyl
    explore: insurance
    type: looker_column
    fields: [shipment.destination, alarm_count, shipment_count, shipment_segment_work.excursion_timing]
    pivots: [shipment_segment_work.excursion_timing]
    filters:
      shipment_segment_work.shipment_id: "-NULL"
      temp_excursion_insurance.severity: '2'
      shipment_segment_work.excursion_timing: "-error"
    sorts: [shipment_segment_work.excursion_timing, shipment_count desc 2]
    limit: 1500
    dynamic_fields: [{category: measure, expression: '', label: Alarm Count, based_on: temp_excursion_insurance.exc_id,
        _kind_hint: measure, measure: alarm_count, type: count_distinct, _type_hint: number},
      {category: measure, expression: '', label: Shipment Count, based_on: shipment.id,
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
    series_types: {}
    series_labels:
      first third - shipment_count: Shipment Count w/Alarms in First Third
      second third - shipment_count: Shipment Count w/Alarms in Second Third
      third third - shipment_count: Shipment Count w/Alarms in Final Third
    defaults_version: 1
    hidden_fields: [alarm_count]
    show_null_points: true
    interpolation: linear
    listen:
      Destination: shipment.destination
      Shipment Arrival Month: shipment.end_date_month
      Company Name: company.name
    row: 247
    col: 0
    width: 19
    height: 11
  filters:
  - name: Company Name
    title: Company Name
    type: field_filter
    default_value: Restaurant Depot - Western Region
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: insurance
    listens_to_filters: []
    field: company.name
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
    field: shipment.end_date_month
  - name: Destination
    title: Destination
    type: field_filter
    default_value: "-#545 San Francisco,-NULL"
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: insurance
    listens_to_filters: []
    field: shipment.destination
