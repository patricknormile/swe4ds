--This model will track devices that have successfully offloaded (for gavi/dos.)
select
    ds.country_grant,
    ds.device_id
from
    {{ ref('gavi_dos_device') }} as ds
where
    exists (
        select 1
        from {{ ref('gavi_dos_device_no_issues') }} as ni
        where ds.device_id = ni.device_id
    )
