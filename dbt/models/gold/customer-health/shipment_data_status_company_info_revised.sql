/* This model now tracks for specific shipments,
how many devices were assigned to that shipment, and how many were actually offloaded? 
It also extracts a month and year from the date of the shipment's departure & arrival
for easier aggregation in a pre-looker scenario.  */

with no_data_devices as (
select
  sd.shipment_id,
  sd.device_id no_data_device_ids
from
  {{ref('shipment_device')}} sd
where
  sd.device_id not in (
    select
        dsd.device_id
    from
        {{ref('data_status_device_date')}} dsd
 )),
counts_data_no_data as (
 select
  sd.shipment_id,
  count(distinct nd.no_data_device_ids) no_data_devices_count,
  count(distinct sd.device_id) shipment_devices_count
from
  {{ref('shipment_device')}} sd 
  left join no_data_devices nd on nd.shipment_id = sd.shipment_id
group by
  sd.shipment_id)

select
    shipment_id,
    no_data_devices_count,
    shipment_devices_count,
    ((shipment_devices_count - no_data_devices_count)/(shipment_devices_count)) offload_rate
from
    counts_data_no_data


  