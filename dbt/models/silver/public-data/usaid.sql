select
   {{ dbt_utils.star(
         from=source('prod_bronze', 'usaid_delivery_history'),
         except=[
            "id",
            "unit_of_measure_per_pack",
            "line_item_quantity",
            "line_item_values",
            "pack_price",
            "unit_price",
            "first_line_designation",
            "line_item_insurance_usd",
            "weight_kilograms",
            "freight_included_in_commodity_cost",
            "pq_first_sent_to_client_date",
            "po_sent_to_vendor_date",
            "scheduled_delivery_date",
            "delivered_to_client_date",
            "delivery_recorded_date"
         ]
      )
   }},
   cast(id as long) as id,
   cast(unit_of_measure_per_pack as int) as unit_of_measure_per_pack,
   cast(line_item_quantity as int) as line_item_quantity,
   cast(line_item_values as float) as line_item_values,
   cast(pack_price as float) as pack_price,
   cast(unit_price as float) as unit_price,
   cast(line_item_insurance_usd as float) as line_item_insurance_usd,
   try_cast(weight_kilograms as int) as weight_kilograms,
   try_cast(freight_included_in_commodity_cost as float) as freight_included_in_commodity_cost,
   first_line_designation = 'Yes' as first_line_designation,
   try_cast(scheduled_delivery_date as date) as scheduled_delivery_date,
   try_cast(delivered_to_client_date as date) as delivered_to_client_date,
   try_cast(pq_first_sent_to_client_date as date) as pq_first_sent_to_client_date,
   try_cast(po_sent_to_vendor_date as date) as po_sent_to_vendor_date
from
    {{source('prod_bronze', 'usaid_delivery_history')}}
