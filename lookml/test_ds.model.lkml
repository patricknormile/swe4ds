connection: "databricks_-_main"

include: "/views/*.view.lkml"

explore: lineage_facility {
  label: "Lineage Inventory & Facilities"

  join: lineage_inventory {
    relationship: one_to_one
    sql_on: ${lineage_facility.id} = ${lineage_inventory.facility_id} ;;
  }
}
