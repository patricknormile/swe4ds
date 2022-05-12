--This calculates the amount of time for each country involved in GAVI and DOS--how long they have spent in 2-8 range
--currently many countries will say they belong to GAVI and DOS--that is because they do. but this will not be the case once i designate specific devices to each project.
{{ config(materialized=('table' if target.name == 'prod' else 'view')) }}
with temp_range as (
    select
        name,
        country_grant,
        id,
        (case
            when temperature between 2 and 8 then 'in 2-8 range'
            when temperature < 2 then 'below 2 C'
            when temperature > 8 then 'above 8 C'
            else 'error'
        end) temp_range,
        shipment_id,
        device_id,
        temperature,
        recorded_at,
        year_month
    from
        {{ref('gavi_dos_shipment_temp_readings')}}),
    final as (
    select
        name company_name,
        id company_id,
        country_grant,
        temp_range,
        shipment_id,
        device_id,
        (count(temperature)*10)/(count(distinct device_id)) mins_in_range,
        ((count(temperature)*10)/60)/(count(distinct device_id)) hours_in_range,
        ((count(temperature)*10)/1440)/(count(distinct device_id)) days_in_range,
        recorded_at
    from
        temp_range
    where
        temperature is not null
    group by
        name,
        id,
        shipment_id,
        device_id,
        country_grant,
        temp_range,
        recorded_at
)
--i'm having this just straight up exclude readings where days in range is greater than 1. i looked into the 4 records that were showing that & they all were after a shipment finished.
select * from final where days_in_range < 1
