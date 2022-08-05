--This model will track devices that have successfully offloaded (for gavi/dos.)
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
        country_grant,
        device_id
    from
        no_issues)
select * from successful_offloads
