- dashboard: producer_price_index
  title: Producer Price Index
  layout: newspaper
  preferred_viewer: dashboards-next
  description: ''
  preferred_slug: rngYhoYDw1QSs4e44OMFWq
  elements:
  - title: PPI - Level 1 Filter
    name: PPI - Level 1 Filter
    model: parsyl
    explore: bls_producer_price_index
    type: looker_line
    fields: [bls_producer_price_index.year_month_month, bls_producer_price_index.item_name,
      bls_producer_price_index.adjusted_index_value]
    pivots: [bls_producer_price_index.item_name]
    fill_fields: [bls_producer_price_index.year_month_month]
    filters:
      bls_producer_price_index.item_name_level_2: ''
      bls_producer_price_index.item_name_level_4: ''
      bls_producer_price_index.item_name_level_6: ''
      bls_producer_price_index.item_name_level_8: ''
      bls_producer_price_index.item_name: ''
    sorts: [bls_producer_price_index.item_name, bls_producer_price_index.year_month_month
        desc]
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
    hidden_pivots: {}
    defaults_version: 1
    hidden_series: []
    note_state: expanded
    note_display: above
    note_text: 'Enter a category from the above graph (ex. Chicken eggs, Raw milk)
      into the filter named "Item Name Level 1" (note: you will need to use "starts
      with" or "contains" for fruit)'
    listen:
      Group Name: bls_producer_price_index.group_name
      Hierarchy Level 1: bls_producer_price_index.hierarchy_level
      Item Name Level 1: bls_producer_price_index.item_name_level_1
    row: 13
    col: 0
    width: 24
    height: 12
  - title: Overview - Level 1 Categories
    name: Overview - Level 1 Categories
    model: parsyl
    explore: bls_producer_price_index
    type: looker_line
    fields: [bls_producer_price_index.year_month_month, bls_producer_price_index.adjusted_index_value,
      bls_producer_price_index.item_name_level_1]
    pivots: [bls_producer_price_index.item_name_level_1]
    fill_fields: [bls_producer_price_index.year_month_month]
    filters: {}
    sorts: [bls_producer_price_index.year_month_month desc]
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
    show_null_points: true
    interpolation: linear
    defaults_version: 1
    listen:
      Group Name: bls_producer_price_index.group_name
      Hierarchy Level Top: bls_producer_price_index.hierarchy_level
    row: 4
    col: 0
    width: 24
    height: 9
  - name: ''
    type: text
    title_text: ''
    subtitle_text: ''
    body_text: '[{"type":"h1","children":[{"text":"Producer Price Index"}],"align":"center"},{"type":"p","children":[{"text":"Use
      this dashboard to look at how much prices have inflated since 2016. The first
      graph shows broad categories of goods at hierarchy level 1. You can filter the
      first graph by “Group Name” to “"},{"text":"Farm products\" and “Processed foods
      and feeds.” ","fontSize":"13px","backgroundColor":"rgba(102, 136, 153, 0.05)","color":"rgb(32,
      39, 46)"}],"id":1677794927873},{"type":"p","id":1677795343542,"children":[{"fontSize":"13px","backgroundColor":"rgba(102,
      136, 153, 0.05)","color":"rgb(32, 39, 46)","text":"The following graphs allow
      you to investigate a goods category with more specificity. If a graph does not
      load and shows “No results,” it may be because there is not a series to that
      level of specificity tracked by the BLS. "}]}]'
    rich_content_json: '{"format":"slate"}'
    row: 0
    col: 0
    width: 24
    height: 4
  - title: PPI - Level 3 Filter
    name: PPI - Level 3 Filter
    model: parsyl
    explore: bls_producer_price_index
    type: looker_line
    fields: [bls_producer_price_index.year_month_month, bls_producer_price_index.item_name,
      bls_producer_price_index.adjusted_index_value]
    pivots: [bls_producer_price_index.item_name]
    fill_fields: [bls_producer_price_index.year_month_month]
    sorts: [bls_producer_price_index.item_name, bls_producer_price_index.year_month_month
        desc]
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
    hidden_pivots: {}
    defaults_version: 1
    hidden_series: []
    note_state: collapsed
    note_display: above
    note_text: Enter a category from the above graph into the filter named "Item Name
      Level 3"
    listen:
      Group Name: bls_producer_price_index.group_name
      Item Name Level 3: bls_producer_price_index.item_name_level_4
      Item Name Level 1: bls_producer_price_index.item_name_level_1
      Item Name Level 2: bls_producer_price_index.item_name_level_2
      Hierarchy Level (3): bls_producer_price_index.hierarchy_level
    row: 37
    col: 0
    width: 24
    height: 12
  - title: PPI - Level 2 Filter
    name: PPI - Level 2 Filter
    model: parsyl
    explore: bls_producer_price_index
    type: looker_line
    fields: [bls_producer_price_index.year_month_month, bls_producer_price_index.item_name,
      bls_producer_price_index.adjusted_index_value]
    pivots: [bls_producer_price_index.item_name]
    fill_fields: [bls_producer_price_index.year_month_month]
    filters:
      bls_producer_price_index.item_name_level_4: ''
      bls_producer_price_index.item_name_level_6: ''
      bls_producer_price_index.item_name_level_8: ''
      bls_producer_price_index.item_name: ''
    sorts: [bls_producer_price_index.item_name, bls_producer_price_index.year_month_month
        desc]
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
    hidden_pivots: {}
    defaults_version: 1
    hidden_series: []
    note_state: collapsed
    note_display: above
    note_text: Enter a category from the above graph into the filter named "Item Name
      Level 2"
    listen:
      Group Name: bls_producer_price_index.group_name
      Hierarchy Level (2): bls_producer_price_index.hierarchy_level
      Item Name Level 1: bls_producer_price_index.item_name_level_1
      Item Name Level 2: bls_producer_price_index.item_name_level_2
    row: 25
    col: 0
    width: 24
    height: 12
  filters:
  - name: Group Name
    title: Group Name
    type: field_filter
    default_value: Farm products
    allow_multiple_values: true
    required: false
    ui_config:
      type: dropdown_menu
      display: inline
      options:
      - Processed foods and feeds
      - Farm products
    model: parsyl
    explore: bls_producer_price_index
    listens_to_filters: [Item Name Level 1]
    field: bls_producer_price_index.group_name
  - name: Item Name Level 1
    title: Item Name Level 1
    type: field_filter
    default_value: Fruits%
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: bls_producer_price_index
    listens_to_filters: []
    field: bls_producer_price_index.item_name_level_1
  - name: Item Name Level 2
    title: Item Name Level 2
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: bls_producer_price_index
    listens_to_filters: []
    field: bls_producer_price_index.item_name_level_2
  - name: Item Name Level 3
    title: Item Name Level 3
    type: field_filter
    default_value: ''
    allow_multiple_values: true
    required: false
    ui_config:
      type: advanced
      display: popover
      options: []
    model: parsyl
    explore: bls_producer_price_index
    listens_to_filters: []
    field: bls_producer_price_index.item_name_level_4
  - name: Hierarchy Level Top
    title: Hierarchy Level Top
    type: field_filter
    default_value: '1'
    allow_multiple_values: true
    required: true
    ui_config:
      type: radio_buttons
      display: inline
      options:
      - '1'
    model: parsyl
    explore: bls_producer_price_index
    listens_to_filters: []
    field: bls_producer_price_index.hierarchy_level
  - name: Hierarchy Level 1
    title: Hierarchy Level 1
    type: field_filter
    default_value: '2'
    allow_multiple_values: true
    required: true
    ui_config:
      type: radio_buttons
      display: inline
      options:
      - '2'
    model: parsyl
    explore: bls_producer_price_index
    listens_to_filters: []
    field: bls_producer_price_index.hierarchy_level
  - name: Hierarchy Level (2)
    title: Hierarchy Level (2)
    type: field_filter
    default_value: '4'
    allow_multiple_values: true
    required: true
    ui_config:
      type: radio_buttons
      display: inline
      options:
      - '4'
    model: parsyl
    explore: bls_producer_price_index
    listens_to_filters: []
    field: bls_producer_price_index.hierarchy_level
  - name: Hierarchy Level (3)
    title: Hierarchy Level (3)
    type: field_filter
    default_value: '6'
    allow_multiple_values: true
    required: true
    ui_config:
      type: radio_buttons
      display: inline
      options:
      - '6'
    model: parsyl
    explore: bls_producer_price_index
    listens_to_filters: []
    field: bls_producer_price_index.hierarchy_level
