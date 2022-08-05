--the time frame on this will need to change once we get official gavi start date.
--this is pulling raw temp data for all gavi & dos devices associated with shipments, and each device should now have a tag indicating which group it belongs to.
--this table will need to be modified once we have an official list of devices designated for gavi and dos.
with temps as (
  select
    c.name,
    c.id,
    gd.device_id,
    gd.shipment_id,
    gd.country_grant,
    dd.temperature,
    dd.recorded_at,
    dd.year_month
  from
    {{ ref('company') }} c
    join {{ref('device')}} d on c.id = d.company_id
    join {{ref('device_data')}} dd on d.id = dd.device_id
    join {{ref('gavi_dos_shipment_devices')}} gd on dd.device_id = gd.device_id
    join {{ref('shipment')}} s on gd.shipment_id = s.id
  where
    d.id in (
      select
        device_id
      from
        {{ ref('gavi_dos_shipment_devices') }}
    )
    and dd.temperature is not null
    and dd.recorded_at > s.start_date_time and dd.recorded_at < s.end_date_time + '14 days' :: interval
)
select distinct * from temps
