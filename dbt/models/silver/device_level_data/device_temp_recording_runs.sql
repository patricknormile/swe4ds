{{
    config(
        materialized=('incremental' if target.name == 'prod' else 'view'),
        unique_key='id'
    )
}}
{#/*
with_lag_time calculates `lag_time` as the time in seconds since the previous
temperature recording on the same device.
*/#}
with with_lag_time as (
  select
    device_id,
    recorded_at,
    to_unix_timestamp(recorded_at) - lag(to_unix_timestamp(recorded_at)) over (
      partition by device_id
      order by
        recorded_at asc
    ) as lag_time
  from
    {{ref('device_data')}}
  where
    has_temperature
    {%- if is_incremental() %}
    and year_month >= date_format((select max(stopped_at) - interval '30' day from {{ this }}), 'yyyyMM')
    {%- endif %}
  order by
    recorded_at asc
),
{#/*
with_run_ids includes `run_id`, which is a counter that is incremented whenever
the time since the last reading differs from  the product profile's configured
interval by more than a small (+/- 2 seconds) amount.
*/#}
with_run_ids as (
  select
    dd.device_id,
    dd.recorded_at,
    sum(
      case
        when dd.lag_time between (coalesce(pp.temperature_interval, 600) - 2)
        and (coalesce(pp.temperature_interval, 600) + 2) then 0
        else 1
      end
    ) over (
      partition by dd.device_id
      order by
        dd.recorded_at
    ) as run_id
  from
    with_lag_time dd
    left outer join {{ref('device_profile')}} dp on dd.device_id = dp.device_id
    left outer join {{ref('product_profile')}} pp on dp.profile_id = pp.id
  where
    dd.lag_time > 0
  order by
    device_id asc,
    recorded_at desc
), with_boundaries as (
  select
    device_id,
    min(recorded_at) as started_at,
    max(recorded_at) as stopped_at
  from
    with_run_ids
  group by
    device_id,
    run_id
  order by
    started_at asc
)
select
  {{ dbt_utils.surrogate_key(['device_id', 'started_at']) }} as id,
  *
from
    with_boundaries
