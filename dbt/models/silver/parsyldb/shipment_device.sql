select
    -- s.id shipment_id,
    sd.shipment_id,
    d.id device_id,
    sd.label,
    sd.shelf_life_lost
from
    {{ source(env_schema('bronze'), 'shipment_device__history') }} sd
    inner join {{ref('device')}} d on sd.device_id = d.device_id_long
    -- inner join {{ref('shipment')}} s on sd.shipment_id = s.id
where
    sd.__until is null
