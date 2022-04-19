select
    sd.shipment_id,
    d.id device_id
from
    {{ source(env_schema('bronze'), 'shipment_device__history') }} sd
    join {{ ref('device')}} d on sd.device_id = d.device_id_long
where
    sd.__until is null
