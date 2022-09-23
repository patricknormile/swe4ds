with passport_uploads as (
  select
    du.gateway_id,
    du.device_id,
    du.latest_sensor_data,
    du.uploaded_at,
    pp.model,
    pp.place_id
  from
    {{ref('device_upload')}} du
    join --this will ensure the gateways in the device_upload table are actually passports
    {{ref('device')}} pp on du.gateway_id = pp.id
  where
    pp.model like '%Passport%'
),
passports_with_shipment_offloads as (
  select
    pu.gateway_id passport_id,
    pu.device_id,
    sd.shipment_id,
    pu.latest_sensor_data,
    pu.uploaded_at,
    pu.model,
    pu.place_id
  from
    passport_uploads pu
    join {{ref('shipment_device')}} sd on pu.device_id = sd.device_id
  where
    pu.latest_sensor_data is not null
),
--now get whether the passports are associated with a facility.
facility_associations as (
select
    pp.passport_id,
    pp.device_id,
    pp.shipment_id,
    pp.latest_sensor_data,
    pp.uploaded_at,
    pp.model,
    pp.place_id,
    p.`type` place_type
from
    passports_with_shipment_offloads pp
    left join {{ref('place')}} p on pp.place_id = p.id)

select
    distinct(passport_id),
    place_id,
    place_type
from
    facility_associations

