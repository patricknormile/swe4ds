-- This model will track devices that have no non-null temp records in the data lake but do have an associated shipment or container
select
    ds.country_grant,
    ds.device_id
from
    {{ ref('gavi_dos_device') }} as ds
where
    not exists (
        select 1
        from {{ ref('gavi_dos_device_no_issues') }} as ni
        where ds.device_id = ni.device_id
    )

--any device ids that show up in no_issues are good, offloading. fine. any devices that do not show up in no issues (i.e. you match it against gavi_dos_device and there's no match) are not fine. , close t
