- dashboard: underwritingshipments_only_
  title: 'Underwriting--Shipments Only '
  layout: newspaper
  preferred_viewer: dashboards-next
  description: ''
  preferred_slug: XqTNHczPz0Wuhma0TLDXtS
  elements:
  - title: Origins and Destinations
    name: Origins and Destinations
    model: parsyl
    explore: insurance
    type: looker_grid
    fields: [shipment.origin, shipment.origin_country, shipment.destination, shipment.destination_country,
      shipment_count]
    filters: {}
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
    header_font_size: 12
    rows_font_size: 12
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    defaults_version: 1
    note_state: expanded
    note_display: hover
    note_text: " "
    listen:
      Origin (Shipment Only): shipment.origin
      Destination (Shipment Only): shipment.destination
      First Conveyance (Shipment Only): shipment.conveyance_1
      Destination Country (Shipment Only): shipment.destination_country
      Origin Country (Shipment Only): shipment.origin_country
      Goods Category (Shipment Only): shipment.goods_category_cleaned
      Shipment Arrival Date (Shipment Only): shipment.end_date_date
      Shipment Duration (hours) (Shipment Only): shipment.hours_shipment_duration
      Industry: company.industry
      Shipment Goods: shipment.goods
      Company Name: stakeholder_mapping.company_name
    row: 33
    col: 5
    width: 16
    height: 10
  - name: ''
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Filter Guide\n\n####All tiles (except for the tiles listed below)\
      \ will change their output if you make a selection from any filter. All filters\
      \ are optional and may be combined in any manner. The tiles detail which filters\
      \ will cause a change in their output. \n\n##Shipment Tiles\n\n* ####**Average\
      \ Shipment Temp** (all filters EXCEPT Shipment Arrival Date)\n* ####**Offload\
      \ Rate** (all filters EXCEPT Shipment Arrival Date)\n* ####**Origins and Destinations**\
      \ (all filters EXCEPT Origin Country and Destination Country)\n\n"
    row: 4
    col: 0
    width: 24
    height: 8
  - title: Shipment Duration vs Elapsed Excursion Days
    name: Shipment Duration vs Elapsed Excursion Days
    model: parsyl
    explore: insurance
    type: looker_scatter
    fields: [shipment.end_date_month, shipment.end_date_time, shipment.start_date_time,
      shipment.hours_shipment_duration, device_count, temp_excursion_insurance.avg_elapsed_exc_days]
    filters:
      shipment.start_date_date: after 2018/01/01
      temp_excursion_insurance.exc_start_date_date: after 2018/01/01
      temp_excursion_insurance.exc_stop_date_date: after 2018/01/01
    sorts: [temp_excursion_insurance.avg_elapsed_exc_days desc]
    limit: 3000
    dynamic_fields: [{category: table_calculation, expression: 'if((diff_days(${shipment.start_date_time},${shipment.end_date_time}))>365,0,diff_days(${shipment.start_date_time},${shipment.end_date_time}))',
        label: Shipment Length (days), value_format: !!null '', value_format_name: !!null '',
        _kind_hint: dimension, table_calculation: shipment_length_days, _type_hint: number,
        is_disabled: true, id: wi0l8RGjmb}, {category: table_calculation, expression: "${shipment.hours_shipment_duration}/24",
        label: Shipment Duration (Days), value_format: !!null '', value_format_name: !!null '',
        _kind_hint: dimension, table_calculation: shipment_duration_days, _type_hint: number,
        id: TiUbgLzFSr}, {category: measure, expression: '', label: Device Count,
        based_on: insurance.id, _kind_hint: measure, measure: device_count, type: count_distinct,
        _type_hint: number, id: 1vy5PLfSNr}, {category: table_calculation, expression: "${temperature_excursion.avg_elapsed_exc_days}/${device_count}",
        label: Excursion Days per Device, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: excursion_days_per_device, _type_hint: number,
        is_disabled: true, id: '058efCsjiZ'}]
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
    y_axes: [{label: Elapsed Excursion Days, orientation: left, series: [{axisId: temperature_excursion.avg_elapsed_exc_days,
            id: temperature_excursion.avg_elapsed_exc_days, name: Elapsed Excursion
              Days}], showLabels: true, showValues: true, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
    x_axis_label: Shipment Duration (days)
    size_by_field: temp_excursion_insurance.avg_elapsed_exc_days
    series_types: {}
    defaults_version: 1
    hidden_fields: [shipment.end_date_month, shipment.end_date_time, shipment.start_date_time,
      shipment.hours_shipment_duration, device_count, temperature_excursion.avg_elapsed_exc_days]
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
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    ordering: none
    show_null_labels: false
    up_color: false
    down_color: false
    total_color: false
    listen:
      Origin (Shipment Only): shipment.origin
      Destination (Shipment Only): shipment.destination
      First Conveyance (Shipment Only): shipment.conveyance_1
      Destination Country (Shipment Only): shipment.destination_country
      Origin Country (Shipment Only): shipment.origin_country
      Goods Category (Shipment Only): shipment.goods_category_cleaned
      Shipment Arrival Date (Shipment Only): shipment.end_date_date
      Shipment Duration (hours) (Shipment Only): shipment.hours_shipment_duration
      Industry: company.industry
      Shipment Goods: shipment.goods
      Company Name: stakeholder_mapping.company_name
    row: 58
    col: 0
    width: 12
    height: 12
  - name: " (2)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: |-
      #Statement of Purpose

      ####The insurance team will use this dashboard to obtain an accurate picture of shipment performance in various scenarios as allowed by the filters. This will allow the insurance team to assess, in a data-driven manner, the risk of underwriting new customers that ship goods under the same or similar scenarios.
    row: 0
    col: 0
    width: 24
    height: 4
  - title: Device Count-Real
    name: Device Count-Real
    model: parsyl
    explore: insurance
    type: single_value
    fields: [device_count]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Device Count, based_on: insurance.id,
        _kind_hint: measure, measure: device_count, type: count_distinct, _type_hint: number}]
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Device Count
    defaults_version: 1
    listen:
      Origin (Shipment Only): shipment.origin
      Destination (Shipment Only): shipment.destination
      First Conveyance (Shipment Only): shipment.conveyance_1
      Destination Country (Shipment Only): shipment.destination_country
      Origin Country (Shipment Only): shipment.origin_country
      Goods Category (Shipment Only): shipment.goods_category_cleaned
      Shipment Arrival Date (Shipment Only): shipment.end_date_date
      Shipment Duration (hours) (Shipment Only): shipment.hours_shipment_duration
      Industry: company.industry
      Shipment Goods: shipment.goods
      Company Name: stakeholder_mapping.company_name
    row: 22
    col: 6
    width: 6
    height: 6
  - title: Shipment Count-Real
    name: Shipment Count-Real
    model: parsyl
    explore: insurance
    type: single_value
    fields: [shipment_count]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: shipment.id,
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
    defaults_version: 1
    listen:
      Origin (Shipment Only): shipment.origin
      Destination (Shipment Only): shipment.destination
      First Conveyance (Shipment Only): shipment.conveyance_1
      Destination Country (Shipment Only): shipment.destination_country
      Origin Country (Shipment Only): shipment.origin_country
      Goods Category (Shipment Only): shipment.goods_category_cleaned
      Shipment Arrival Date (Shipment Only): shipment.end_date_date
      Shipment Duration (hours) (Shipment Only): shipment.hours_shipment_duration
      Industry: company.industry
      Shipment Goods: shipment.goods
      Company Name: stakeholder_mapping.company_name
    row: 22
    col: 0
    width: 6
    height: 6
  - name: " (3)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Origins/Destinations\n\n####The origins and destinations table should\
      \ be used to understand broad shipment route information. The table will populate\
      \ with origins and destinations specific to the filters chosen, and these can\
      \ be relied upon with 95% confidence outside of the continent of Africa. "
    row: 30
    col: 0
    width: 24
    height: 3
  - name: " (4)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: |-
      #Overview and Count Data

      ####This section provides a high level shipment performance overview based on the chosen filters. Underwriters can see at a glance device, shipment, and alarm counts, as well as overall offload rate, and average shipment temperatures in this first row. Higher shipment and device counts and an offload rate above 95% signal more reliable data, and lower alarm counts and shipment temps between -15C and 10C typically signal relatively good shipment performance. Each subsequent section offers a more detailed look at the content in the overview tiles.





      ####Underwriters should consider the following guidance when assessing shipment and device counts (and by extension, their confidence in the data). Counts below 20 should be considered anecdotal, and broad conclusions should not be drawn. Counts between 20 and 100 should be considered low-to-mid quality data, and conclusions may be cautiously drawn. Counts above 100 should be considered mid-to-high quality data, and more confident conclusions may be drawn. Counts above 500 likely represent highly trustworthy aggregate data, and highly confident conclusions may be drawn.
    row: 15
    col: 0
    width: 24
    height: 7
  - name: " (5)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Excursion Tiles\n\n####The excursion tiles are a proxy for shipment\
      \ performance. More warnings, alarms, and elapsed excursion days (or fractions\
      \ of days)  mean devices are experiencing greater temperature instability. Goods\
      \ quality may be affected as a result of that instability.\n\n####The \"Shipment\
      \ Duration vs. Elapsed Excursion Days\" tile shows total excursion days associated\
      \ with different shipment durations. Dots increase in size as the value of elapsed\
      \ excursion days increases.\n\n####**Please note that there may be dots on the\
      \ \"Shipment Duration vs. Elapsed Excursion Days\" graph that indicate excursion\
      \ days exceeding the duration of the shipment itself. This, while ideally becoming\
      \ less common, is normal. In the data set powering this graph, excursions are\
      \ included that happen up to 30 days after the shipment ends to allow for situations\
      \ where shippers are not able to offload data until several weeks after the\
      \ shipment has ended.**\n\n####If dots on the \"Shipment Duration vs. Elapsed\
      \ Excursion Days\" graph are concentrated in a linear, sloped (but largely horizontal)\
      \ pattern, there may be a relationship between longer shipments and more time\
      \ spent out of spec.\n\n####If dots on the \"Shipment Duration vs. Elapsed Excursion\
      \ Days\" graph are concentrated in a linear, vertical pattern, shipment duration\
      \ probably does not play a role in the time the shipment spends out of spec.\
      \ \n\n####The \"Average Excursions per Device per Shipment\" tile tracks the\
      \ severity of excursions experienced. Warnings and alarms indicate that a device\
      \ is further out of spec when it triggers an alarm or warning vs. an excursion.\
      \ The graph is normalized so that no excursion numbers are inflated due to higher\
      \ device usage or higher shipment volume at any time.\n\n####Any amount of time\
      \ a shipment spends out of spec may be significant (or lead to a claim!) depending\
      \ on the context and its profile. Currently, at Parsyl, there is not a universal,\
      \ goods-based standard of how many warnings, alarms, or days out spec is \"\
      good\" vs \"mediocre\" vs. \"bad\". Until that standard is developed, it's best\
      \ to treat any excursions, warnings, or alarms as potentially risky, and to\
      \ consider excursion frequency and length on a relative basis when comparing\
      \ between different scenarios or time periods."
    row: 47
    col: 0
    width: 24
    height: 11
  - name: " (6)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Shipment Duration by Arrival Date\n\n####This tile allows the underwriter\
      \ to assess seasonal patterns in shipment duration.\n\n####This will also allow\
      \ underwriters to make recommendations to clients about more efficient times\
      \ of year to ship if necessary. Since longer shipments have more chances to\
      \ experience more temperature abuse, underwriters may also assess riskier times\
      \ of year by using this graph to assess when shipments are longer vs. shorter.\n\
      \n####Shipment duration is displayed via a boxplot. If the boxplot is concentrated\
      \ towards the lower end of the graph, the shipments that month were overall\
      \ shorter in duration, and vice versa. If the boxplot is stretched out from\
      \ the bottom of the graph towards the top, shipments that month varied more\
      \ in their duration. The line through the center of the box represents the median\
      \ shipment duration, or the duration most shipments were closest to. Each of\
      \ these descriptive statistics regarding shipment duration are available if\
      \ you hover your mouse over the boxplot itself. "
    row: 72
    col: 0
    width: 24
    height: 8
  - name: " (7)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Temperature\n\n####This tiles paint a more detailed picture of a\
      \ group of shipments' temperature distribution in different scenarios. \n\n\
      ####The boxplot chart shows the median, min, and max temperatures recorded monthly.\n\
      \n####Boxes with a midline closer to the top of the box indicate temperatures\
      \ skewed towards the maximum, i.e. shipments arriving that month were warmer\
      \  more often. Boxes with a midline closer to the bottom of the box indicate\
      \ temperatures skewed towards the minimum, i.e. shipments arriving that month\
      \ were colder more often. \n\n####Temps above 20C were excluded to account for\
      \ the frequent occurrence of shipment devices being left out and on while packing\
      \ and unpacking goods. "
    row: 95
    col: 0
    width: 24
    height: 6
  - title: Average Excursions per Shipment
    name: Average Excursions per Shipment
    model: parsyl
    explore: insurance
    type: looker_line
    fields: [shipment.end_date_month, count_of_exc_id, temp_excursion_insurance.severity,
      shipment_count_1]
    pivots: [temp_excursion_insurance.severity]
    fill_fields: [shipment.end_date_month]
    filters: {}
    sorts: [shipment.end_date_month desc, temp_excursion_insurance.severity]
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Shipment Count, based_on: avg_exc_per_dev.shipment_id,
        _kind_hint: measure, measure: shipment_count, type: count_distinct, _type_hint: number},
      {category: table_calculation, expression: 'if(is_null(${avg_exc_per_dev.exc_per_dev}/${shipment_count}),0,${avg_exc_per_dev.exc_per_dev}/${shipment_count})',
        label: Excursions per Device per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: excursions_per_device_per_shipment,
        _type_hint: number, is_disabled: true}, {measure: count_of_exc_id, based_on: temp_excursion_insurance.exc_id,
        expression: '', label: Count of Exc ID, type: count_distinct, _kind_hint: measure,
        _type_hint: number}, {category: measure, expression: '', label: Shipment Count,
        based_on: shipment.id, _kind_hint: measure, measure: shipment_count_1, type: count_distinct,
        _type_hint: number}, {category: table_calculation, expression: "${count_of_exc_id}/${shipment_count_1}",
        label: Excursions per Shipment, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: excursions_per_shipment, _type_hint: number}]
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
    series_labels:
      0 - excursions_per_device_per_shipment: Excursion
      1 - excursions_per_device_per_shipment: Warning
      2 - excursions_per_device_per_shipment: Alarm
      0 - excursions_per_shipment: Excursion
      1 - excursions_per_shipment: Warning
      2 - excursions_per_shipment: Alarm
    hidden_fields: [count_of_exc_id, shipment_count_1]
    defaults_version: 1
    listen:
      Origin (Shipment Only): shipment.origin
      Destination (Shipment Only): shipment.destination
      First Conveyance (Shipment Only): shipment.conveyance_1
      Destination Country (Shipment Only): shipment.destination_country
      Origin Country (Shipment Only): shipment.origin_country
      Goods Category (Shipment Only): shipment.goods_category_cleaned
      Shipment Arrival Date (Shipment Only): shipment.end_date_date
      Shipment Duration (hours) (Shipment Only): shipment.hours_shipment_duration
      Industry: company.industry
      Shipment Goods: shipment.goods
      Company Name: stakeholder_mapping.company_name
    row: 58
    col: 12
    width: 12
    height: 12
  - title: Alarm Count
    name: Alarm Count
    model: parsyl
    explore: insurance
    type: single_value
    fields: [excursion_count]
    filters:
      temp_excursion_insurance.severity: '2'
    limit: 500
    dynamic_fields: [{category: measure, expression: '', label: Excursion Count, based_on: temp_excursion_insurance.exc_id,
        _kind_hint: measure, measure: excursion_count, type: count_distinct, _type_hint: number}]
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Alarm Count
    value_format: "#,##0"
    conditional_formatting: [{type: equal to, value: !!null '', background_color: "#26ADF0",
        font_color: !!null '', color_application: {collection_id: parsyl, palette_id: parsyl-sequential-0},
        bold: false, italic: false, strikethrough: false, fields: !!null ''}]
    defaults_version: 1
    listen:
      Origin (Shipment Only): shipment.origin
      Destination (Shipment Only): shipment.destination
      First Conveyance (Shipment Only): shipment.conveyance_1
      Destination Country (Shipment Only): shipment.destination_country
      Origin Country (Shipment Only): shipment.origin_country
      Goods Category (Shipment Only): shipment.goods_category_cleaned
      Shipment Arrival Date (Shipment Only): shipment.end_date_date
      Shipment Duration (hours) (Shipment Only): shipment.hours_shipment_duration
      Industry: company.industry
      Shipment Goods: shipment.goods
      Company Name: stakeholder_mapping.company_name
    row: 22
    col: 12
    width: 6
    height: 6
  - title: Avg Shipment Temp
    name: Avg Shipment Temp
    model: parsyl
    explore: insurance
    type: single_value
    fields: [device_data.avg_temp]
    filters:
      device_data.temperature: "<20"
      device_data.datetime_filter: 6 months
      shipment.id: "-NULL"
      device_data.event_datetime_date: 6 months
    limit: 500
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Average Shipment Temp (last 6 mo, Celsius)
    defaults_version: 1
    note_state: collapsed
    note_display: hover
    note_text: "This tile shows the average shipment temperature in the last 6 months.\
      \ The value will change if you choose a new company name, goods category, origin\
      \ or destination country, or first conveyance. To optimize query times, this\
      \ tile will only ever show the avg shipment temperature in the last 6 months\
      \ and will not change when you select a new shipment arrival date. \n\nTemp\
      \ is in degrees Celsius."
    listen:
      Origin (Shipment Only): shipment.origin
      Destination (Shipment Only): shipment.destination
      First Conveyance (Shipment Only): shipment.conveyance_1
      Destination Country (Shipment Only): shipment.destination_country
      Origin Country (Shipment Only): shipment.origin_country
      Goods Category (Shipment Only): shipment.goods_category_cleaned
      Shipment Duration (hours) (Shipment Only): shipment.hours_shipment_duration
      Industry: company.industry
      Shipment Goods: shipment.goods
      Company Name: stakeholder_mapping.company_name
    row: 22
    col: 18
    width: 5
    height: 6
  - name: " (8)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 12
    col: 10
    width: 4
    height: 3
  - name: " (9)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 43
    col: 8
    width: 4
    height: 2
  - name: " (10)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 28
    col: 8
    width: 4
    height: 2
  - name: " (11)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 93
    col: 10
    width: 4
    height: 2
  - name: " (12)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 45
    col: 9
    width: 4
    height: 2
  - name: " (13)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 70
    col: 10
    width: 4
    height: 2
  - title: Descriptive Temperature Stats by Arrival Month
    name: Descriptive Temperature Stats by Arrival Month
    model: parsyl
    explore: insurance
    type: looker_boxplot
    fields: [shipment.end_date_month, device_data.min_temp, device_data.25_perc_temp,
      device_data.med_temp, device_data.75_perc_temp, device_data.max_temp]
    fill_fields: [shipment.end_date_month]
    filters:
      device_data.temperature: "<=20"
    sorts: [shipment.end_date_month desc]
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
    y_axis_labels: [Temperature (C)]
    x_axis_label: Shipment Arrival Month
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
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    listen:
      Origin (Shipment Only): shipment.origin
      Destination (Shipment Only): shipment.destination
      First Conveyance (Shipment Only): shipment.conveyance_1
      Destination Country (Shipment Only): shipment.destination_country
      Origin Country (Shipment Only): shipment.origin_country
      Goods Category (Shipment Only): shipment.goods_category_cleaned
      Shipment Arrival Date (Shipment Only): shipment.end_date_month
      Shipment Duration (hours) (Shipment Only): shipment.hours_shipment_duration
      Industry: company.industry
      Shipment Goods: shipment.goods
      Company Name: stakeholder_mapping.company_name
    row: 101
    col: 0
    width: 24
    height: 14
  - title: Shipment Duration by Arrival Month
    name: Shipment Duration by Arrival Month
    model: parsyl
    explore: insurance
    type: looker_boxplot
    fields: [shipment.end_date_month, shipment.min_duration, shipment.25_perc_duration,
      shipment.med_duration, shipment.75_perc_duration, shipment.max_duration]
    fill_fields: [shipment.end_date_month]
    filters:
      shipment.days_shipment_duration: "[0, 365]"
    sorts: [shipment.end_date_month desc]
    limit: 500
    column_limit: 50
    dynamic_fields: [{category: table_calculation, expression: 'round(${shipment.min_duration}/24,3)',
        label: Min Duration (Days), value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: min_duration_days, _type_hint: number,
        is_disabled: true}, {category: table_calculation, expression: 'round(${shipment.25_perc_duration}/24,3)',
        label: 25 Perc Duration (Days), value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: 25_perc_duration_days, _type_hint: number,
        is_disabled: true}, {category: table_calculation, expression: 'round(${shipment.med_duration}/24,3)',
        label: Median Duration (Days), value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: median_duration_days, _type_hint: number,
        is_disabled: true}, {category: table_calculation, expression: 'round(${shipment.75_perc_duration}/24,3)',
        label: 75 Perc Duration (Days), value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: 75_perc_duration_days, _type_hint: number,
        is_disabled: true}, {category: table_calculation, expression: 'round(${shipment.max_duration}/24,3)',
        label: Max Duration (Days), value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: max_duration_days, _type_hint: number,
        is_disabled: true}]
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
    y_axis_labels: [Shipment Duration (Days)]
    x_axis_label: Shipment Arrival Month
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
    hidden_fields:
    listen:
      Origin (Shipment Only): shipment.origin
      Destination (Shipment Only): shipment.destination
      First Conveyance (Shipment Only): shipment.conveyance_1
      Destination Country (Shipment Only): shipment.destination_country
      Origin Country (Shipment Only): shipment.origin_country
      Goods Category (Shipment Only): shipment.goods_category_cleaned
      Shipment Arrival Date (Shipment Only): shipment.end_date_date
      Shipment Duration (hours) (Shipment Only): shipment.hours_shipment_duration
      Industry: company.industry
      Shipment Goods: shipment.goods
      Company Name: stakeholder_mapping.company_name
    row: 80
    col: 0
    width: 24
    height: 13
  - name: " (14)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 115
    col: 0
    width: 24
    height: 2
  - name: " (15)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 121
    col: 0
    width: 24
    height: 2
  - name: " (16)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 117
    col: 0
    width: 24
    height: 2
  - name: " (17)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: ''
    row: 119
    col: 0
    width: 24
    height: 2
  filters:
  - name: Company Name
    title: Company Name
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: insurance
    listens_to_filters: []
    field: stakeholder_mapping.company_name
  - name: Shipment Goods
    title: Shipment Goods
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: popover
    model: parsyl
    explore: insurance
    listens_to_filters: []
    field: shipment.goods
  - name: Goods Category (Shipment Only)
    title: Goods Category (Shipment Only)
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: popover
      options: []
    model: parsyl
    explore: insurance
    listens_to_filters: [Origin Country (Shipment Only)]
    field: shipment.goods_category_cleaned
  - name: Origin Country (Shipment Only)
    title: Origin Country (Shipment Only)
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: popover
      options: []
    model: parsyl
    explore: insurance
    listens_to_filters: [Name, Goods Category (Shipment Only)]
    field: shipment.origin_country
  - name: Destination Country (Shipment Only)
    title: Destination Country (Shipment Only)
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: popover
      options: []
    model: parsyl
    explore: insurance
    listens_to_filters: [Name, Goods Category (Shipment Only), Origin Country (Shipment
        Only)]
    field: shipment.destination_country
  - name: Shipment Arrival Date (Shipment Only)
    title: Shipment Arrival Date (Shipment Only)
    type: field_filter
    default_value: 6 month
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: insurance
    listens_to_filters: []
    field: shipment.end_date_date
  - name: First Conveyance (Shipment Only)
    title: First Conveyance (Shipment Only)
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: dropdown_menu
      display: inline
      options: []
    model: parsyl
    explore: insurance
    listens_to_filters: [Destination Country (Shipment Only), Origin Country (Shipment
        Only)]
    field: shipment.conveyance_1
  - name: Shipment Duration (hours) (Shipment Only)
    title: Shipment Duration (hours) (Shipment Only)
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options:
      - '1'
      - '2'
      - '3'
    model: parsyl
    explore: insurance
    listens_to_filters: []
    field: shipment.hours_shipment_duration
  - name: Origin (Shipment Only)
    title: Origin (Shipment Only)
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: popover
      options: []
    model: parsyl
    explore: insurance
    listens_to_filters: [Goods Category (Shipment Only), Origin Country (Shipment
        Only)]
    field: shipment.origin
  - name: Destination (Shipment Only)
    title: Destination (Shipment Only)
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: tag_list
      display: popover
      options: []
    model: parsyl
    explore: insurance
    listens_to_filters: [Origin (Shipment Only), Goods Category (Shipment Only), Origin
        Country (Shipment Only)]
    field: shipment.destination
  - name: Industry
    title: Industry
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: insurance
    listens_to_filters: []
    field: company.industry
