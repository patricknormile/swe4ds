- dashboard: lineage_phase_1_v3do_not_use
  title: Lineage Phase 1 V3-do not use
  layout: newspaper
  preferred_viewer: dashboards-next
  description: ''
  preferred_slug: h5ljNtfx3ItiJzsd1F2NaU
  elements:
  - title: 'Lineage Phase 1 V1 Draft '
    name: 'Lineage Phase 1 V1 Draft '
    model: parsyl
    explore: lineage_facility
    type: single_value
    fields: [lineage_inventory.weighted_average_dwell_time]
    sorts: [lineage_inventory.weighted_average_dwell_time]
    limit: 500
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
    single_value_title: Average Dwell Time in Days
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
    note_state: collapsed
    note_display: hover
    note_text: Filterable by Warehouse Customer Name and Goods Temperature Category
    listen:
      Warehouse Customer Name: lineage_inventory.warehouse_customer_name
      'Goods Temperature Category ': lineage_inventory.temp_category
      Warehouse Name: lineage_facility.name
      Shipment Received Month: lineage_inventory.received_datetime_month
      Product Description: lineage_inventory.product_description
      Commodity: lineage_inventory.commodity
    row: 63
    col: 16
    width: 8
    height: 19
  - title: Lineage Facility Dwell Times
    name: Lineage Facility Dwell Times
    model: parsyl
    explore: lineage_facility
    type: looker_map
    fields: [lineage_facility.name, lineage_inventory.weighted_average_dwell_time,
      lineage_facility.facility_location, lineage_inventory.temp_category]
    pivots: [lineage_inventory.temp_category]
    filters: {}
    sorts: [lineage_inventory.temp_category, lineage_inventory.weighted_average_dwell_time
        desc 0]
    limit: 500
    query_timezone: America/Denver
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
    map_marker_units: pixels
    map_marker_proportional_scale_type: linear
    map_marker_color_mode: fixed
    show_view_names: false
    show_legend: true
    quantize_map_value_colors: false
    reverse_map_value_colors: false
    map_marker_color: ["#29ACF0", "#063554", "#42718D", "#FCD873"]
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
    note_state: collapsed
    note_display: hover
    note_text: Filterable by Warehouse Customer Name and Goods Temperature Category
    listen:
      Warehouse Customer Name: lineage_inventory.warehouse_customer_name
      'Goods Temperature Category ': lineage_inventory.temp_category
      Warehouse Name: lineage_facility.name
      Shipment Received Month: lineage_inventory.received_datetime_month
      Product Description: lineage_inventory.product_description
      Commodity: lineage_inventory.commodity
    row: 82
    col: 0
    width: 24
    height: 25
  - title: Top 10 Product Descriptions
    name: Top 10 Product Descriptions
    model: parsyl
    explore: lineage_facility
    type: looker_grid
    fields: [lineage_inventory.product_description, palette_count]
    sorts: [palette_count desc 0]
    limit: 10
    dynamic_fields: [{category: measure, expression: '', label: Palette Count, based_on: lineage_inventory.quantity,
        _kind_hint: measure, measure: palette_count, type: sum, _type_hint: number,
        id: TWJYHyzJLE}]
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
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    defaults_version: 1
    series_types: {}
    listen:
      Warehouse Customer Name: lineage_inventory.warehouse_customer_name
      'Goods Temperature Category ': lineage_inventory.temp_category
      Warehouse Name: lineage_facility.name
      Shipment Received Month: lineage_inventory.received_datetime_month
      Product Description: lineage_inventory.product_description
      Commodity: lineage_inventory.commodity
    row: 57
    col: 0
    width: 24
    height: 6
  - title: Palette Quantity
    name: Palette Quantity
    model: parsyl
    explore: lineage_facility
    type: single_value
    fields: [sum_of_quantity]
    limit: 500
    dynamic_fields: [{measure: sum_of_quantity, based_on: lineage_inventory.quantity,
        expression: '', label: Sum of Quantity, type: sum, _kind_hint: measure, _type_hint: number,
        id: 3ZRz3aFtGq}]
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
    single_value_title: Palette Count
    defaults_version: 1
    listen:
      Warehouse Customer Name: lineage_inventory.warehouse_customer_name
      'Goods Temperature Category ': lineage_inventory.temp_category
      Warehouse Name: lineage_facility.name
      Shipment Received Month: lineage_inventory.received_datetime_month
      Product Description: lineage_inventory.product_description
      Commodity: lineage_inventory.commodity
    row: 6
    col: 16
    width: 8
    height: 14
  - title: Lineage Facilities & Number of Palettes Recorded
    name: Lineage Facilities & Number of Palettes Recorded
    model: parsyl
    explore: lineage_facility
    type: looker_map
    fields: [sum_of_quantity, lineage_facility.name, lineage_facility.facility_location,
      lineage_inventory.temp_category]
    pivots: [lineage_inventory.temp_category]
    sorts: [lineage_inventory.temp_category, sum_of_quantity desc 0]
    limit: 500
    dynamic_fields: [{measure: sum_of_quantity, based_on: lineage_inventory.quantity,
        expression: '', label: Sum of Quantity, type: sum, _kind_hint: measure, _type_hint: number,
        id: 3ZRz3aFtGq}]
    query_timezone: America/Denver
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
    map_marker_units: pixels
    map_marker_proportional_scale_type: linear
    map_marker_color_mode: fixed
    show_view_names: false
    show_legend: true
    quantize_map_value_colors: false
    reverse_map_value_colors: false
    map_marker_color: ["#29ACF0", "#063554", "#42718D", "#FCD873"]
    custom_color_enabled: true
    show_single_value_title: true
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    single_value_title: Palette Count
    defaults_version: 1
    series_types: {}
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
    listen:
      Warehouse Customer Name: lineage_inventory.warehouse_customer_name
      'Goods Temperature Category ': lineage_inventory.temp_category
      Warehouse Name: lineage_facility.name
      Shipment Received Month: lineage_inventory.received_datetime_month
      Product Description: lineage_inventory.product_description
      Commodity: lineage_inventory.commodity
    row: 36
    col: 0
    width: 24
    height: 15
  - name: ''
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Pallet Volume \n\n##The count tile in this section shows the total\
      \ number of pallets in the entire Lineage data set, and is filterable by warehouse\
      \ customer name, goods temperature category, and warehouse name. \n\n##The map\
      \ below plots circles for each physical Lineage location in the data set. Up\
      \ to 4 concentric, distinct circles may be plotted for each individual location,\
      \ representing each of the 4 main goods temperature categories–fresh, frozen,\
      \ not refrigerated (ambient), and ultra cold. The corresponding colors are in\
      \ the map legend in the lower left hand corner. The circles are proportionally\
      \ sized based on pallet volume--larger circles represent facilities and goods\
      \ temperature categories with more pallets, and vice versa. This map is filterable\
      \ by warehouse customer name, goods temperature category, and warehouse name.\
      \ \n\n##Additionally, users may hover over any circle on the map to view a tooltip\
      \ with the facility name, goods temp category, and pallet volume."
    row: 6
    col: 0
    width: 16
    height: 14
  - name: " (2)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Dwell Time \n\n##Dwell time is defined as the elapsed days between\
      \ the time a P.O. arrives into a Lineage facility and the time it leaves that\
      \ same facility. Dwell time is normalized to account for varying pallet counts\
      \ in P.O.s. \n\n##The count tile for dwell time shows the weighted average for\
      \ the entire dataset. This tile may be filtered by warehouse customer name,\
      \ goods temperature category, or warehouse name, and it will update to reflect\
      \ those constraints. \n\n##The map below plots circles for each physical Lineage\
      \ location in the data set. Up to 4 concentric, distinct circles may be plotted\
      \ for each individual location, representing each of the 4 main goods temperature\
      \ categories--fresh, frozen, not refrigerated (ambient), and ultra cold. The\
      \ map legend is in the lower left hand corner. The circles are sized proportionate\
      \ to the weighted average dwell time for each goods temperature category--a\
      \ larger circle reflects a longer average dwell time for that goods category,\
      \ and vice versa. This map is filterable by warehouse customer name, goods temperature\
      \ category, and warehouse name. \n\n##The map has tooltips that will show the\
      \ goods temperature category, warehouse name, and weighted average dwell time\
      \ when the user hovers over one of the circles. "
    row: 63
    col: 0
    width: 16
    height: 19
  - name: " (3)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Top 10 Product Descriptions \n\n##The table below returns the top\
      \ 10 product descriptions as determined by the associated palette volume. By\
      \ default, the table shows the top 10 product descriptions in the entire data\
      \ set. It is filterable by warehouse customer name, goods temperature category,\
      \ and warehouse name. "
    row: 51
    col: 0
    width: 24
    height: 6
  - name: " (4)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Statement of Purpose\n\n##This dashboard represents a preliminary\
      \ data share from Lineage. It is not inclusive of all existing Lineage facilities.\
      \ (as of Oct 2022) \n\n###This dashboard will help underwriters understand who\
      \ is moving what product through Lineage facilities, and  how often they are\
      \ doing so, and how long those products typically stay in a facility before\
      \ moving on."
    row: 0
    col: 0
    width: 24
    height: 6
  - name: " (5)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Goods Temperature Category Definitions \n\n* ####Ultracold goods:\
      \ average temperature of less than 0F.\n\n* ####Frozen goods: average temperature\
      \ between 0-32F. \n\n* ####Fresh goods: average temperature between 32 and 41F.\
      \ \n\n* ####Non-refrigerated goods: average temperature above 41F. \n\n#Commodity\
      \ Categories \n\n###Commodity categories were generated using a machine learning\
      \ model. The model looks at raw descriptions in the data set and assigns a category\
      \ based on those raw descriptions. \n\n###A null commodity category indicates\
      \ the model was not able to reliably assign a commodity category. The counts\
      \ of null commodity categories within each goods temperature category were left\
      \ in the visualization to draw attention to the number of pallets that were\
      \ not able to be assigned a commodity category, but do have a temperature category. "
    row: 20
    col: 15
    width: 9
    height: 16
  - title: "% Pallets Dumped"
    name: "% Pallets Dumped"
    model: parsyl
    explore: lineage_facility
    type: single_value
    fields: [sum_of_quantity, lineage_inventory.dumped]
    fill_fields: [lineage_inventory.dumped]
    sorts: [pallets_dumped desc]
    limit: 500
    dynamic_fields: [{measure: sum_of_quantity, based_on: lineage_inventory.quantity,
        expression: '', label: Sum of Quantity, type: sum, _kind_hint: measure, _type_hint: number},
      {category: table_calculation, expression: 'sum(${sum_of_quantity})', label: total_pallets,
        value_format: !!null '', value_format_name: !!null '', _kind_hint: measure,
        table_calculation: total_pallets, _type_hint: number}, {category: table_calculation,
        expression: 'if(${lineage_inventory.dumped}=yes, ${sum_of_quantity},null)',
        label: dumped_quantity, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: dumped_quantity, _type_hint: number},
      {category: table_calculation, expression: "${dumped_quantity}/${total_pallets}",
        label: "% Pallets Dumped", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: pallets_dumped, _type_hint: number}]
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
    single_value_title: "% Pallets Dumped"
    series_types: {}
    hidden_fields: [sum_of_quantity, total_pallets, dumped_quantity]
    defaults_version: 1
    listen:
      Warehouse Customer Name: lineage_inventory.warehouse_customer_name
      'Goods Temperature Category ': lineage_inventory.temp_category
      Warehouse Name: lineage_facility.name
      Shipment Received Month: lineage_inventory.received_datetime_month
      Product Description: lineage_inventory.product_description
      Commodity: lineage_inventory.commodity
    row: 116
    col: 0
    width: 6
    height: 6
  - title: "% Pallets Returned"
    name: "% Pallets Returned"
    model: parsyl
    explore: lineage_facility
    type: single_value
    fields: [sum_of_quantity, lineage_inventory.returned]
    fill_fields: [lineage_inventory.returned]
    sorts: [pallets_returned desc]
    limit: 500
    dynamic_fields: [{measure: sum_of_quantity, based_on: lineage_inventory.quantity,
        expression: '', label: Sum of Quantity, type: sum, _kind_hint: measure, _type_hint: number},
      {category: table_calculation, expression: 'sum(${sum_of_quantity})', label: total_pallets,
        value_format: !!null '', value_format_name: !!null '', _kind_hint: measure,
        table_calculation: total_pallets, _type_hint: number}, {category: table_calculation,
        expression: 'if(${lineage_inventory.returned}=yes, ${sum_of_quantity},null)',
        label: returned_quantity, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: returned_quantity, _type_hint: number},
      {category: table_calculation, expression: "${returned_quantity}/${total_pallets}",
        label: "% Pallets Returned", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: pallets_returned, _type_hint: number}]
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
    single_value_title: "% Pallets Returned"
    series_types: {}
    hidden_fields: [sum_of_quantity, total_pallets, dumped_quantity, returned_quantity]
    defaults_version: 1
    listen:
      Warehouse Customer Name: lineage_inventory.warehouse_customer_name
      'Goods Temperature Category ': lineage_inventory.temp_category
      Warehouse Name: lineage_facility.name
      Shipment Received Month: lineage_inventory.received_datetime_month
      Product Description: lineage_inventory.product_description
      Commodity: lineage_inventory.commodity
    row: 110
    col: 0
    width: 6
    height: 6
  - title: Pallet Quantity by Commodity and Temperature Category
    name: Pallet Quantity by Commodity and Temperature Category
    model: parsyl
    explore: lineage_facility
    type: looker_column
    fields: [lineage_inventory.commodity, sum_of_quantity, lineage_inventory.temp_category]
    pivots: [lineage_inventory.temp_category]
    sorts: [lineage_inventory.temp_category, sum_of_quantity desc 0]
    limit: 500
    dynamic_fields: [{measure: sum_of_quantity, based_on: lineage_inventory.quantity,
        expression: '', label: Sum of Quantity, type: sum, _kind_hint: measure, _type_hint: number}]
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
    trellis: pivot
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
    y_axes: [{label: Pallet Volume, orientation: left, series: [{axisId: sum_of_quantity,
            id: fresh - sum_of_quantity, name: Fresh}, {axisId: sum_of_quantity, id: frozen
              - sum_of_quantity, name: Frozen}, {axisId: sum_of_quantity, id: no_temp
              - sum_of_quantity, name: No Temp Caategory}, {axisId: sum_of_quantity,
            id: not refrigerated - sum_of_quantity, name: Not Refrigerated}, {axisId: sum_of_quantity,
            id: ultra cold - sum_of_quantity, name: Ultra Cold}, {axisId: sum_of_quantity,
            id: lineage_inventory.temp_category___null - sum_of_quantity, name: "∅"}],
        showLabels: true, showValues: true, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
    hidden_series: [lineage_inventory.temp_category___null - sum_of_quantity, no_temp
        - sum_of_quantity]
    series_types: {}
    series_colors:
      ultra cold - sum_of_quantity: "#20e5ed"
      no_temp - sum_of_quantity: "#61bfe3"
      fresh - sum_of_quantity: "#2abbff"
    series_labels:
      fresh - sum_of_quantity: Fresh
      frozen - sum_of_quantity: Frozen
      no_temp - sum_of_quantity: No Temp Category
      not refrigerated - sum_of_quantity: Not Refrigerated
      ultra cold - sum_of_quantity: Ultra Cold
    custom_color_enabled: true
    show_single_value_title: true
    single_value_title: "% Pallets Returned"
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    hidden_fields: [dumped_quantity]
    defaults_version: 1
    listen:
      Warehouse Customer Name: lineage_inventory.warehouse_customer_name
      'Goods Temperature Category ': lineage_inventory.temp_category
      Warehouse Name: lineage_facility.name
      Shipment Received Month: lineage_inventory.received_datetime_month
      Product Description: lineage_inventory.product_description
      Commodity: lineage_inventory.commodity
    row: 20
    col: 0
    width: 15
    height: 16
  - title: Pallet Counts with and Without Temp Abuse
    name: Pallet Counts with and Without Temp Abuse
    model: parsyl
    explore: lineage_facility
    type: looker_column
    fields: [sum_of_quantity, lineage_inventory.excursion_flag]
    fill_fields: [lineage_inventory.excursion_flag]
    sorts: [sum_of_quantity desc 0]
    limit: 500
    dynamic_fields: [{measure: sum_of_quantity, based_on: lineage_inventory.quantity,
        expression: '', label: Sum of Quantity, type: sum, _kind_hint: measure, _type_hint: number}]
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
    y_axes: [{label: Pallet Volume, orientation: left, series: [{axisId: sum_of_quantity,
            id: fresh - sum_of_quantity, name: Fresh}, {axisId: sum_of_quantity, id: frozen
              - sum_of_quantity, name: Frozen}, {axisId: sum_of_quantity, id: no_temp
              - sum_of_quantity, name: No Temp Caategory}, {axisId: sum_of_quantity,
            id: not refrigerated - sum_of_quantity, name: Not Refrigerated}, {axisId: sum_of_quantity,
            id: ultra cold - sum_of_quantity, name: Ultra Cold}, {axisId: sum_of_quantity,
            id: lineage_inventory.temp_category___null - sum_of_quantity, name: "∅"}],
        showLabels: true, showValues: true, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
    x_axis_label: Had Temp Abuse?
    hidden_series: [lineage_inventory.temp_category___null - sum_of_quantity]
    series_types: {}
    series_colors:
      ultra cold - sum_of_quantity: "#20e5ed"
    series_labels:
      fresh - sum_of_quantity: Fresh
      frozen - sum_of_quantity: Frozen
      no_temp - sum_of_quantity: No Temp Caategory
      not refrigerated - sum_of_quantity: Not Refrigerated
      ultra cold - sum_of_quantity: Ultra Cold
    custom_color_enabled: true
    show_single_value_title: true
    single_value_title: "% Pallets Returned"
    show_comparison: false
    comparison_type: value
    comparison_reverse_colors: false
    show_comparison_label: true
    enable_conditional_formatting: false
    conditional_formatting_include_totals: false
    conditional_formatting_include_nulls: false
    hidden_fields: [dumped_quantity]
    defaults_version: 1
    listen:
      Warehouse Customer Name: lineage_inventory.warehouse_customer_name
      'Goods Temperature Category ': lineage_inventory.temp_category
      Warehouse Name: lineage_facility.name
      Shipment Received Month: lineage_inventory.received_datetime_month
      Product Description: lineage_inventory.product_description
      Commodity: lineage_inventory.commodity
    row: 115
    col: 10
    width: 6
    height: 7
  - title: "% Pallets With Temp Abuse"
    name: "% Pallets With Temp Abuse"
    model: parsyl
    explore: lineage_facility
    type: single_value
    fields: [sum_of_quantity, lineage_inventory.excursion_flag]
    fill_fields: [lineage_inventory.excursion_flag]
    sorts: [with_exc_flag desc]
    limit: 500
    dynamic_fields: [{measure: sum_of_quantity, based_on: lineage_inventory.quantity,
        expression: '', label: Sum of Quantity, type: sum, _kind_hint: measure, _type_hint: number},
      {category: table_calculation, expression: 'sum(${sum_of_quantity})', label: total
          pallets, value_format: !!null '', value_format_name: '', _kind_hint: measure,
        table_calculation: total_pallets, _type_hint: number}, {category: table_calculation,
        expression: 'if(${lineage_inventory.excursion_flag}=yes,${sum_of_quantity},null)',
        label: total_pallets_with_exc_flag, value_format: !!null '', value_format_name: !!null '',
        _kind_hint: measure, table_calculation: total_pallets_with_exc_flag, _type_hint: number},
      {category: table_calculation, expression: "${total_pallets_with_exc_flag}/${total_pallets}",
        label: "% with exc flag", value_format: !!null '', value_format_name: percent_2,
        _kind_hint: measure, table_calculation: with_exc_flag, _type_hint: number}]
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
    single_value_title: "% Pallets Had Temp Abuse"
    x_axis_gridlines: false
    y_axis_gridlines: true
    show_view_names: false
    y_axes: [{label: Pallet Volume, orientation: left, series: [{axisId: sum_of_quantity,
            id: fresh - sum_of_quantity, name: Fresh}, {axisId: sum_of_quantity, id: frozen
              - sum_of_quantity, name: Frozen}, {axisId: sum_of_quantity, id: no_temp
              - sum_of_quantity, name: No Temp Caategory}, {axisId: sum_of_quantity,
            id: not refrigerated - sum_of_quantity, name: Not Refrigerated}, {axisId: sum_of_quantity,
            id: ultra cold - sum_of_quantity, name: Ultra Cold}, {axisId: sum_of_quantity,
            id: lineage_inventory.temp_category___null - sum_of_quantity, name: "∅"}],
        showLabels: true, showValues: true, unpinAxis: false, tickDensity: default,
        tickDensityCustom: 5, type: linear}]
    show_y_axis_labels: true
    show_y_axis_ticks: true
    y_axis_tick_density: default
    y_axis_tick_density_custom: 5
    show_x_axis_label: true
    x_axis_label: Had Temp Abuse?
    show_x_axis_ticks: true
    y_axis_scale_mode: linear
    x_axis_reversed: false
    y_axis_reversed: false
    plot_size_by_field: false
    trellis: ''
    stacking: ''
    limit_displayed_rows: false
    hidden_series: [lineage_inventory.temp_category___null - sum_of_quantity]
    legend_position: center
    series_types: {}
    point_style: none
    series_colors:
      ultra cold - sum_of_quantity: "#20e5ed"
    series_labels:
      fresh - sum_of_quantity: Fresh
      frozen - sum_of_quantity: Frozen
      no_temp - sum_of_quantity: No Temp Caategory
      not refrigerated - sum_of_quantity: Not Refrigerated
      ultra cold - sum_of_quantity: Ultra Cold
    show_value_labels: false
    label_density: 25
    x_axis_scale: auto
    y_axis_combined: true
    ordering: none
    show_null_labels: false
    show_totals_labels: false
    show_silhouette: false
    totals_color: "#808080"
    hidden_fields: [dumped_quantity, sum_of_quantity, total_pallets, total_pallets_with_exc_flag]
    defaults_version: 1
    listen:
      Warehouse Customer Name: lineage_inventory.warehouse_customer_name
      'Goods Temperature Category ': lineage_inventory.temp_category
      Warehouse Name: lineage_facility.name
      Shipment Received Month: lineage_inventory.received_datetime_month
      Product Description: lineage_inventory.product_description
      Commodity: lineage_inventory.commodity
    row: 110
    col: 10
    width: 6
    height: 5
  - name: " (6)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "#Dump Rate, Return Rate, Temp Abuse Rate "
    row: 107
    col: 0
    width: 24
    height: 3
  - name: " (7)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: '####A shipment is flagged as "dumped" or "returned" when its destination
      or outbound order number contains the word "dump" or "return". Usually when
      items are "dumped", it''s by customer request. Customers might request items
      dumped for a variety of reasons, including temperature abuse, expired goods,
      or oversupply. More information is needed from Lineage to differentiate between
      these reasons.'
    row: 110
    col: 6
    width: 4
    height: 12
  - name: " (8)"
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: "* ####Shipments are designated as having had \"temperature abuse\"\
      \ based on a shipment’s temperature storage class (frozen, fresh, etc.) and\
      \ its commodity category (seafood, meat, fruit, etc.). \n\n\n* ####Specifically,\
      \ \"temperature abuse\"  happens if a shipment's incoming probe temperature\
      \ is outside of the recommended range set by the USDA. \n\n\n* ####Note that\
      \ these recommended ranges are wide and meant to encompass all subtypes of the\
      \ commodity category. \n\n\n* ####For example, the USDA recommends a wide range\
      \ of temperatures for fresh fruit depending on the type of fruit. Because we\
      \ do not differentiate between types of fruit on this dashboard, the range is\
      \ wide and covers all recommended storage temperatures for all types of fruit.\
      \ Also note that some goods do not have recommended temperature ranges and therefore\
      \ cannot be designated as having had temperature abuse. For example, dried meat\
      \ does not have a recommended range."
    row: 110
    col: 16
    width: 8
    height: 12
  filters:
  - name: Warehouse Customer Name
    title: Warehouse Customer Name
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: lineage_facility
    listens_to_filters: []
    field: lineage_inventory.warehouse_customer_name
  - name: 'Goods Temperature Category '
    title: 'Goods Temperature Category '
    type: field_filter
    default_value: -NULL,-"no_temp"
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: lineage_facility
    listens_to_filters: [Warehouse Customer Name]
    field: lineage_inventory.temp_category
  - name: Warehouse Name
    title: Warehouse Name
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: lineage_facility
    listens_to_filters: []
    field: lineage_facility.name
  - name: Shipment Received Month
    title: Shipment Received Month
    type: field_filter
    default_value: 12 month
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: lineage_facility
    listens_to_filters: []
    field: lineage_inventory.received_datetime_month
  - name: Product Description
    title: Product Description
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
    model: parsyl
    explore: lineage_facility
    listens_to_filters: []
    field: lineage_inventory.product_description
  - name: Commodity
    title: Commodity
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: checkboxes
      display: popover
    model: parsyl
    explore: lineage_facility
    listens_to_filters: []
    field: lineage_inventory.commodity
