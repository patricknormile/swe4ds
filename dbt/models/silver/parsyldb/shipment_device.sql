select
    s.id shipment_id,
    d.id device_id,
    sd.label,
    sd.shelf_life_lost
from
    {{ source('prod_bronze', 'shipment_device__history') }} sd
    inner join {{ref('device_filtered')}} d on sd.device_id = d.device_id_long
    inner join {{ref('shipment_filtered')}} s on sd.shipment_id = s.id
where
    sd.__until is null
