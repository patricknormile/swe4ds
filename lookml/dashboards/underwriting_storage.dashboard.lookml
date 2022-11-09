- dashboard: underwritingstorage_only
  title: Underwriting--Storage Only (LookML)
  layout: newspaper
  preferred_viewer: dashboards-next
  description: ''
  preferred_slug: UDg1gQw9nEa8OWq8zRUQF5
  elements:
  - name: ''
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Filter Guide\n\n####All tiles (except for the tiles listed below)\
      \ will change their output if you make a selection from any filter. All filters\
      \ are optional and may be combined in any manner. The tiles detail which filters\
      \ will cause a change in their output. \n\n##Storage Tiles \n\n* ####**Device\
      \ Count and Asset Count by Profile Type** (will change when a new Company Name\
      \ or new Temp Profile Type is selected. No other filters apply).\n* ####**Device\
      \ Count and Asset Count by Company** (will change when a new Temp Profile Type\
      \ is selected. No other filters apply). \n* ####**Asset Count and Total Monitoring\
      \ Time by Profile Type** (will change when a new Temp Profile Type is selected.\
      \ No other filters apply). \n* ####**Descriptive Temp Stats by Profile Type**\
      \ (not filterable. Will always show data for the last month). \n* ####**Descriptive\
      \ Temp Stats Monthly** (will change when a new Temp Profile Type is selected.\
      \ No other filters apply). \n* ####**Average Excursions per Device per Container-Filterable\
      \ by Profile Type** (will change when a new Temp Profile Type or Excursion Start\
      \ Month is selected, no other filters apply). \n* ####**Elapsed Excursion Hours\
      \ over Time -Filterable by Profile Type** (will change when a new Temp Profile\
      \ Type or Excursion Start Month is selected, no other filters apply.) \n"
    row: 4
    col: 0
    width: 23
    height: 11
  - name: " (2)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: |-
      #Statement of Purpose

      ####The insurance team will use this dashboard to obtain an accurate picture of storage performance in various scenarios as allowed by the filters. This will allow the insurance team to assess, in a data-driven manner, the risk of underwriting new customers that store goods under the same or similar scenarios.
    row: 0
    col: 0
    width: 24
    height: 4
  - name: " (3)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 15
    col: 10
    width: 4
    height: 2
  - name: " (4)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Storage Data\n\n###This section of the dashboard represents Parsyl's\
      \ available storage data on risk management customers that have valid product\
      \ profile information available. Currently, goods information is not widely\
      \ available for storage customers, so product profile information has been surfaced\
      \ for storage instead. Users may select \"ambient\", \"fresh\", \"frozen\",\
      \ \"live\" or \"vaccine\" as \"profile types\", which are meant to stand in\
      \ as a highly generalized proxy for goods until such context data is available.\n\
      \n\n###Storage monitoring is less mature at Parsyl than shipment monitoring,\
      \ so the data are necessarily limited. Therefore, all data in this section should\
      \ be taken as anecdotal and representative of a limited range of experience,\
      \ as of May 2022. These data can still provide insight into trends and will\
      \ become more reliable as we grow our storage monitoring business, but should\
      \ currently be taken with a grain of salt. "
    row: 17
    col: 0
    width: 24
    height: 7
  - name: " (5)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "##Descriptive Temperature Data\n\n####This section displays descriptive\
      \ statistics on raw temperature data associated with storage assets. The boxplot\
      \ with 'profile type' as the X axis will always show descriptive statistics\
      \ on last month's temperature data. \n\n####This section may be used as a more\
      \ holistic way to understand the temperature performance of different profile\
      \ types and months. Instead of just assessing temperature abuse, underwriters\
      \ may use the boxplots to assess temperature consistency and volatility, which\
      \ may not be as easily assessed using only excursions. "
    row: 51
    col: 0
    width: 24
    height: 7
  - name: " (6)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 135
    col: 0
    width: 24
    height: 2
  - name: " (7)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 49
    col: 0
    width: 24
    height: 2
  - name: " (8)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 83
    col: 0
    width: 24
    height: 2
  - name: " (9)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#####The \"Company List\" tile will change its output when a different\
      \ temperature profile type is selected. This tile is intended to act as a jumping\
      \ off point for further exploration on the web app if need be. \n\n##### For\
      \ example, much of Prairie Farms' storage data is classified as 'frozen'. An\
      \ underwriter may wish to view frozen data in aggregate on this dashboard, and\
      \ then, seeing that Prairie Farms shows up on the company list tile when 'frozen'\
      \ is selected, they may wish to view Prairie Farms' page on the web app for\
      \ further details."
    row: 58
    col: 8
    width: 8
    height: 6
  - name: " (10)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "## Temperature Excursions \n\n#### This section offers underwriters\
      \ insight into the nature of temperature abuse experienced by devices monitoring\
      \ storage assets. In general, underwriters will notice that the average excursions\
      \ per device per container will be lower than the average excursions per device\
      \ per shipment, as storage is often more stable than shipments. \n\n####The\
      \ “Average Excursions per Device per Container-Filterable by Profile Type” normalizes\
      \ the number of excursions, warnings, and alarms experienced by storage assets.\
      \ This normalization ensures that no individual month will show more excursions,\
      \ warnings, or alarms because there were more devices monitoring storage assets\
      \ that month, or because there were more active storage assets that month. This\
      \ graph may be filtered to assess the performance of specific product profile\
      \ types, with more warnings and alarms indicating poorer performance than fewer\
      \ warnings and alarms. \n\n####Any amount of time a storage asset  spends out\
      \ of spec may be significant (or lead to a claim!) depending on the context\
      \ and its profile. Currently, at Parsyl, there is not a universal, goods-based\
      \ standard of how many warnings, alarms, or days out spec is “good” vs “mediocre”\
      \ vs. “bad”. Until that standard is developed, it’s best to treat any excursions,\
      \ warnings, or alarms as potentially risky, and to consider excursion frequency\
      \ and length on a relative basis when comparing between different scenarios\
      \ or time periods.\n\n####Note that alarms are the highest severity in out of\
      \ spec time, warnings are less severe than alarms, and excursions are less severe\
      \ than warnings. "
    row: 104
    col: 0
    width: 24
    height: 11
  - name: " (11)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 102
    col: 0
    width: 24
    height: 2
  - name: " (12)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "####The chart below offers a complementary perspective to the average\
      \ excursions chart. This tile plots excursions, warnings, and alarms over time,\
      \ but by the time spent out of spec instead of the average count of excursions/warnings/alarms.\
      \ For each month, the number of hours spent out of spec at each severity level\
      \ are added up and presented as a line graph. Assets that recorded more alarms\
      \ than excursions likely experienced more temperature abuse. Additionally, assets\
      \ that spent more time in a warning state than in an excursion state also experienced\
      \ more temperature abuse. "
    row: 129
    col: 0
    width: 24
    height: 6
  - name: " (13)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "####This boxplot  shows monthly descriptive temperature statistics\
      \ for all profile types by default, and will always show these descriptive statistics\
      \ for the previous 12 months. A new profile type may be selected and this graph\
      \ will update to reflect that selection."
    row: 85
    col: 0
    width: 24
    height: 3
  - name: " (14)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: '####In total,16 risk management customers have profile data available.
      The distribution of their data is detailed in the "Device Count and Asset Count
      by Company" bar chart. The distribution of containers and devices associated
      with each storage profile can be found in the "Device Count and Asset Count
      by Profile Type" bar chart. '
    row: 30
    col: 0
    width: 24
    height: 6
  - name: " (15)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: '###"Asset-years of Monitoring Time" will update when you select a
      new company name or temp profile type. It is calculated by dividing the total
      number of temp readings under the chosen filter conditions by 52,560, which
      is the maximum number of temp readings taken in one year. '
    row: 24
    col: 8
    width: 8
    height: 6
  - title: Asset-Years of Storage Monitoring Time
    name: Asset-Years of Storage Monitoring Time
    model: parsyl
    explore: container
    type: single_value
    fields: [sum_of_hours_duration]
    filters:
      container_place.container_id: "-NULL"
    limit: 500
    dynamic_fields: [{measure: sum_of_hours_duration, based_on: device_temp_recording_runs.hours_duration,
        expression: '', label: Sum of Hours Duration, type: sum, _kind_hint: measure,
        _type_hint: number}, {category: table_calculation, expression: "${sum_of_hours_duration}/8760",
        label: Asset-Years of Monitoring Time, value_format: !!null '', value_format_name: decimal_0,
        _kind_hint: measure, table_calculation: asset_years_of_monitoring_time, _type_hint: number}]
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
    single_value_title: Asset-Years of Monitoring Time
    hidden_fields: [sum_of_hours_duration]
    defaults_version: 1
    listen:
      Storage Excursion Start Month: temp_excursion_insurance.exc_start_date_month
      Storage Profile Type: device_profile.profile_type
      Company Name: company.name
      Market: company.market
    row: 24
    col: 0
    width: 8
    height: 6
  - title: Device Count & Asset Count by Company
    name: Device Count & Asset Count by Company
    model: parsyl
    explore: container
    type: looker_column
    fields: [device_count, asset_count, company.name]
    filters:
      container_place.container_id: "-NULL"
    sorts: [device_count desc 0]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Device Count, based_on: device.id,
        _kind_hint: measure, measure: device_count, type: count_distinct, _type_hint: number},
      {category: measure, expression: '', label: Asset Count, based_on: container_place.container_id,
        _kind_hint: measure, measure: asset_count, type: count_distinct, _type_hint: number}]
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
    x_axis_label: Company Name
    series_types: {}
    custom_color_enabled: true
    show_single_value_title: true
    single_value_title: ''
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    hidden_fields: []
    defaults_version: 1
    listen:
      Storage Excursion Start Month: temp_excursion_insurance.exc_start_date_month
      Storage Profile Type: device_profile.profile_type
      Company Name: company.name
      Market: company.market
    row: 36
    col: 0
    width: 24
    height: 13
  - title: Companies Matching Selected Profile Type
    name: Companies Matching Selected Profile Type
    model: parsyl
    explore: container
    type: looker_grid
    fields: [company.name]
    filters:
      container_place.container_id: "-NULL"
    sorts: [company.name]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Device Count, based_on: device.id,
        _kind_hint: measure, measure: device_count, type: count_distinct, _type_hint: number},
      {category: measure, expression: '', label: Asset Count, based_on: container_place.container_id,
        _kind_hint: measure, measure: asset_count, type: count_distinct, _type_hint: number}]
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
      company.name: Company Name
    x_axis_gridlines: false
    y_axis_gridlines: true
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
    single_value_title: ''
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    hidden_fields: []
    defaults_version: 1
    listen:
      Storage Excursion Start Month: temp_excursion_insurance.exc_start_date_month
      Storage Profile Type: device_profile.profile_type
      Company Name: company.name
      Market: company.market
    row: 58
    col: 0
    width: 7
    height: 14
  - title: Average Alarms per Asset-Filterable by Profile Type
    name: Average Alarms per Asset-Filterable by Profile Type
    model: parsyl
    explore: container
    type: looker_line
    fields: [alarms, temp_excursion_insurance.exc_start_date_month, asset_count]
    fill_fields: [temp_excursion_insurance.exc_start_date_month]
    filters:
      temp_excursion_insurance.severity: '2'
    sorts: [temp_excursion_insurance.exc_start_date_month desc]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Alarms, based_on: temp_excursion_insurance.exc_id,
        _kind_hint: measure, measure: alarms, type: count_distinct, _type_hint: number},
      {category: measure, expression: '', label: Asset Count, based_on: container_place.container_id,
        _kind_hint: measure, measure: asset_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: "${alarms}/${asset_count}", label: Avg
          Alarms per Asset, value_format: !!null '', value_format_name: decimal_0,
        _kind_hint: measure, table_calculation: avg_alarms_per_asset, _type_hint: number}]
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
    show_null_points: true
    interpolation: linear
    x_axis_label: Month/Year
    defaults_version: 1
    hidden_fields: [alarms, asset_count]
    listen:
      Storage Excursion Start Month: temp_excursion_insurance.exc_start_date_month
      Storage Profile Type: device_profile.profile_type
      Company Name: company.name
      Market: company.market
    row: 115
    col: 0
    width: 24
    height: 14
  - title: Storage Descriptive Temp Stats Monthly, Filterable by Profile Type
    name: Storage Descriptive Temp Stats Monthly, Filterable by Profile Type
    model: parsyl
    explore: container
    type: looker_boxplot
    fields: [device_data.min_temp, device_data.25_perc_temp, device_data.med_temp,
      device_data.75_perc_temp, device_data.max_temp, device_data.recorded_month]
    fill_fields: [device_data.recorded_month]
    sorts: [device_data.recorded_month desc]
    limit: 500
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
    y_axis_labels: [Temperature (c)]
    x_axis_label: Storage Recorded Month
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
    listen:
      Storage Recorded Month: device_data.recorded_month
      Company Name: company.name
      Market: company.market
    row: 88
    col: 0
    width: 24
    height: 14
  - title: Descriptive Temp Stats in the Last Month by Profile Type
    name: Descriptive Temp Stats in the Last Month by Profile Type
    model: parsyl
    explore: container
    type: looker_boxplot
    fields: [device_data.min_temp, device_data.25_perc_temp, device_data.med_temp,
      device_data.75_perc_temp, device_data.max_temp, device_profile.profile_type]
    filters:
      device_data.recorded_month: 1 months
      device_profile.profile_type: "-NULL"
    sorts: [device_data.min_temp desc 0]
    limit: 500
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
    y_axis_labels: [Temperature (c)]
    x_axis_label: Storage Recorded Month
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
    listen:
      Company Name: company.name
      Market: company.market
    row: 72
    col: 0
    width: 23
    height: 11
  - title: Excursion Hours Over Time
    name: Excursion Hours Over Time
    model: parsyl
    explore: container
    type: looker_line
    fields: [temp_excursion_insurance.exc_start_date_month, temp_excursion_insurance.severity,
      temp_excursion_insurance.avg_elapsed_exc_min]
    pivots: [temp_excursion_insurance.severity]
    fill_fields: [temp_excursion_insurance.exc_start_date_month]
    filters:
      temp_excursion_insurance.exc_stop_date_month: after 2018/01/01
    sorts: [temp_excursion_insurance.severity, temp_excursion_insurance.exc_start_date_month
        desc]
    limit: 500
    dynamic_fields: [{category: table_calculation, expression: "${temp_excursion_insurance.avg_elapsed_exc_min}/60",
        label: Average Excursion Hours, value_format: !!null '', value_format_name: decimal_0,
        _kind_hint: measure, table_calculation: average_excursion_hours, _type_hint: number}]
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
    show_null_points: true
    interpolation: linear
    x_axis_label: Recorded Excursion Start Month
    series_types: {}
    series_labels:
      0 - average_excursion_hours: Excursion
      1 - average_excursion_hours: Warning
      2 - average_excursion_hours: Alarm
    defaults_version: 1
    hidden_fields: [temp_excursion_insurance.avg_elapsed_exc_min]
    listen:
      Storage Excursion Start Month: temp_excursion_insurance.exc_start_date_month
      Storage Profile Type: device_profile.profile_type
      Company Name: company.name
      Market: company.market
    row: 137
    col: 0
    width: 23
    height: 10
  filters:
  - name: Storage Excursion Start Month
    title: Storage Excursion Start Month
    type: field_filter
    default_value: 12 month
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: container
    listens_to_filters: []
    field: temp_excursion_insurance.exc_start_date_month
  - name: Storage Profile Type
    title: Storage Profile Type
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: container
    listens_to_filters: []
    field: device_profile.profile_type
  - name: Company Name
    title: Company Name
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: popover
    model: parsyl
    explore: container
    listens_to_filters: []
    field: company.name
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
    field: device_data.recorded_month
  - name: Market
    title: Market
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: button_group
      display: inline
    model: parsyl
    explore: container
    listens_to_filters: []
    field: company.market
