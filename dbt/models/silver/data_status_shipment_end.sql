/* This model matches shipment ids with devices that are associated
with those shipments, as well as whether they offloaded data to the 
platform after the shipment start date and within 30 days of the 
shipment end date. There may be multiple entries for each device and shipment
end date, but this is because the shipments only have one end date, but a 
device may offload data multiple times before or within 30 days of that end date.*/
{{ config(materialized=('table' if target.name == 'prod' else 'view')) }}
with data_offload as (
    select
        s.id shipment_id,
        dsd.device_id,
        dsd.data_offload,
        s.end_date_time ship_end_date
    from
        {{ ref('data_status_device_date') }} dsd
        join {{ ref('shipment_device') }} sd on dsd.device_id = sd.device_id
        join {{ ref('shipment') }} s on sd.shipment_id = s.id
    where
        dsd.date_time between s.start_date_time and (s.end_date_time + interval '30' day)
        and s.end_date_time > s.start_date_time
), shipments_offloaded_devices as (
    select
        count(distinct device_id) offloaded_devices,
        shipment_id
    from
        data_offload
    where
        data_offload = 1
    group by
        shipment_id
), shipment_device_count as (
  select
    count(distinct device_id) ship_devs,
    shipment_id
  from
    {{ ref('shipment_device') }}
  group by
    shipment_id
)

select
    so.shipment_id,
    sd.ship_devs,
    so.offloaded_devices
from
    shipments_offloaded_devices so
join shipment_device_count sd on so.shipment_id = sd.shipment_id
