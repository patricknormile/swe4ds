--stores storage devices associated with gavi, no shipments. will need to modify once device info comes in for gavi.
select distinct
    dc.device_id,
    dc.container_id,
    gd.country_grant
from
    {{ref('device_container_latest')}} dc
    inner join {{ ref('gavi_dos_device') }} gd on dc.device_id = gd.device_id

