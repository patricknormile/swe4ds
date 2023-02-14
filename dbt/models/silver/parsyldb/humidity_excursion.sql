with source_table as (
select
    {{dbt_utils.star(from=source('prod_bronze', 'humidity_excursion__history'), except=["__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'humidity_excursion__history') }}
where
    __until is null),
converted_timestamps as (
select
    id,
    device_id,
    to_timestamp(`start`/1000) exc_start_date_time,
    to_timestamp(`stop`/1000) exc_stop_date_time,
    threshold,
    polarity,
    maximum,
    minimum,
    mean,
    median,
    updated_at,
    created_at,
    severity,
    type
from
    source_table),
filtered as (
select
    *
from
    converted_timestamps
where
    severity is not null
    and exc_start_date_time >= '2018-01-01'
    and (
      exc_stop_date_time > exc_start_date_time
      or exc_stop_date_time is null
    )),
final as (
select
    * except(polarity,severity),
    case
        when polarity is false then 'dry'
        when polarity is true then 'wet'
    end as polarity,
    case
        when severity = 0 then 'excursion'
        when severity = 1 then 'warning'
        when severity = 2 then 'alarm'
    end as severity
from
    filtered)

select * from final

