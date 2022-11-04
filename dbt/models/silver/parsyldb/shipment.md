{% docs table_shipment %}
This model contains the shipments created in the production system. The table
'shipment_filtered' performs the filtering operations below, and the final
'shipment' table performs the augmentation steps listed below.

### Filtering--shipment_filtered table.

- Shipments belonging to test companies
- Records starting before `2018-01-01`. Most of these are invalid timestamps.
- Records with a duration of less than 30 minutes, including records with
  negative durations.
- Deduplicates records on unique values of `(origin_id, destination_id, start,
  stop, company_id)`

### Augmentation--Final 'shipment' table.

This model adds a category to the goods being monitored on the shipment. In
general, we should use `goods_category` rather than `goods` to group shipment by
contents. The mapping of goods to category is managed externally in Parsyl data
tools.

We extract the various identifiers that may be present in the `identifiers` column of the original table. Any shipment may have zero or more of the following identifiers:

- bill_of_lading
- container_number
- purchase_order
- air_waybill
- advanced_ship_notice

It also adds fields that track means of conveyance: `conveyance_1` and
`conveyance_2`.

This model also adds a boolean flag that describes whether an individual shipment has data or not.

{% enddocs %}
