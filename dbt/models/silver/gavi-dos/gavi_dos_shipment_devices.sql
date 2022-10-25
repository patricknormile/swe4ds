--stores shipment devices associated with gavios, no storage. will need to modify once device info comes in for gavi/dos.
select
    gd.device_id,
    gd.country_grant,
    sd.shipment_id
from
    {{ ref('gavi_dos_device') }} gd
    inner join {{ ref('shipment_device') }} sd on sd.device_id = gd.device_id
