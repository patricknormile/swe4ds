--This model will track devices that have successfully offloaded (for gavi/dos.)
with no_issues as (
    select 
        ds.country_grant,
        ds.device_id,
        count(dt.temperature) temp_points
    from
        {{ref('gavi_dos_devices')}} ds
       left join {{ref('device_temp_time')}} dt on ds.device_id = dt.device_id
    where
        dt.temperature is not null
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
