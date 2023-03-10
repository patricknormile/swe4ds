connection: "databricks_-_main"

include: "/views/**/*.view.lkml"

label: "Insurance"

explore: fct_port_call {
  label: "Port Calls"

  join: dim_port_call_profile {
    view_label: "Port Call Profile"
    type: inner
    relationship: many_to_one
    foreign_key: port_call_profile_key
  }

  join: dim_maritime_vessel {
    view_label: "Vessel"
    type: inner
    relationship: many_to_one
    foreign_key: maritime_vessel_key
  }

  join: dim_maritime_port {
    view_label: "Port"
    type: inner
    relationship: many_to_one
    foreign_key: maritime_port_key
  }

  join: dim_locality {
    view_label: "Locality"
    type: inner
    relationship: many_to_one
    foreign_key: locality_key
  }
}

explore: fct_berth_call {
  label: "Berth Calls"

  join: dim_maritime_object {
    view_label: "Maritime Object"
    type: inner
    relationship: many_to_one
    foreign_key: maritime_object_key
  }

  join: dim_maritime_vessel {
    view_label: "Vessel"
    type: inner
    relationship: many_to_one
    foreign_key: maritime_vessel_key
  }

  join: dim_maritime_port {
    view_label: "Port"
    type: inner
    relationship: many_to_one
    foreign_key: maritime_port_key
  }

  join: dim_maritime_terminal {
    view_label: "Terminal"
    type: inner
    relationship: many_to_one
    foreign_key: maritime_terminal_key
  }

  join: dim_maritime_berth {
    view_label: "Berth"
    type: inner
    relationship: many_to_one
    foreign_key: maritime_berth_key
  }

  join: dim_locality {
    view_label: "Locality"
    type: inner
    relationship: many_to_one
    foreign_key: locality_key
  }
}

explore: fct_ais_movement {
  label: "AIS Movement"

  join: dim_maritime_object {
    view_label: "Maritime Object"
    type: inner
    relationship: many_to_one
    foreign_key: maritime_object_key
  }

  join: dim_maritime_vessel {
    view_label: "Vessel"
    type: inner
    relationship: many_to_one
    foreign_key: maritime_vessel_key
  }

  join: dim_locality {
    view_label: "Locality"
    type: inner
    relationship: many_to_one
    foreign_key: locality_key
  }
}
