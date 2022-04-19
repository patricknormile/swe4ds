/* This model now tracks for specific shipments,
how many devices were assigned to that shipment, and how many were actually offloaded? 
It also extracts a month and year from the date of the shipment's departure & arrival
for easier aggregation in a pre-looker scenario.  */
select
  c.name company_name,
  c.id company_id,
  dsd.shipment_id,
  s.start_date_time ship_start_date,
  s.end_date_time ship_end_date,
  dsd.ship_devs,
  dsd.offloaded_devices
from
  {{ref('data_status_shipment_end')}} dsd
  left join {{ref('shipment')}} s on dsd.shipment_id = s.id
  left join {{ref('company')}} c on s.company_id = c.id
  