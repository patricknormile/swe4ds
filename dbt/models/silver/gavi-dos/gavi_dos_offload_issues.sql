--This model will track devices that have no non-null temp records in the data lake but do have an associated shipment or container
with no_issues as (
    select
        ds.country_grant,
        ds.device_id,
        count(dd.temperature) temp_points
    from
        {{source('prod_bronze', 'gavi_dos_device')}} ds
       left join {{ref('device_data')}} dd on ds.device_id = dd.device_id
    where
        dd.temperature is not null
    group by
        ds.country_grant,
        ds.device_id
),
successful_offloads as (
    select
        device_id,
        country_grant
    from
        no_issues)
select
    ds.country_grant,
    ds.device_id
from
    {{source('prod_bronze', 'gavi_dos_device')}} ds
where
    ds.device_id not in (
        select
            device_id
        from
            successful_offloads
    )

--any device ids that show up in no_issues are good, offloading. fine. any devices that do not show up in no issues (i.e. you match it against gavi_dos_device and there's no match) are not fine. , close t
