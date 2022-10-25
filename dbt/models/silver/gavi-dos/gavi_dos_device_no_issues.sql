select
    ds.country_grant,
    ds.device_id,
    count(dd.temperature) temp_points
from
    {{ ref('gavi_dos_device') }} ds
    inner join {{ ref('device_data') }} dd on ds.device_id = dd.device_id and dd.has_temperature
group by
    ds.country_grant,
    ds.device_id
