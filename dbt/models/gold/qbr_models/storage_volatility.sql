{# /*Weekly Percent Changes have been scored for
average, min, and max temps based on their respective
75th and 90th percentiles. Green = below 75th percentile.
Yellow = between 75th and 90th percentile. Red = above 90th percentile.
This varies for each measure, so they aren't the same numbers universally.
Most data falls between -1000 and 1000 % change weekly, so anything outside of that
has been removed for consistency's sake. */ #}

{{
    config(
        materialized=('incremental'),
        partition_by=['year_month'],
        unique_key='id'
    )
}}
with single_device_data as (
  select
    device_id,
    recorded_at :: date recorded_date,
    year_month,
    temperature
  from
    {{ref('device_data')}}
  where
    temperature is not null
),
grouped_device_data as (
  select
    device_id,
    year_month,
    recorded_date,
    min(temperature) min_temp,
    max(temperature) max_temp,
    avg(temperature) avg_temp
  from
    single_device_data
  group by
    recorded_date,
    device_id,
    year_month
),
devices_containers_temps as (
  select
    dc.container_id,
    gd.year_month,
    gd.device_id,
    gd.recorded_date,
    gd.min_temp,
    gd.max_temp,
    gd.avg_temp
  from
    grouped_device_data gd
    join {{ref('device_container')}} dc on gd.device_id = dc.device_id
  where
    gd.recorded_date >= dc.associated_at
    and (dc.disassociated_at is null or gd.recorded_date <= dc.disassociated_at)
),
--now calculate a % change from the previous week.think this merits a self join.
weekly_perc_changes as (
  select
    dt1.container_id,
    dt1.year_month,
    dt1.recorded_date,
    round(
      ((first(dt2.min_temp)- try_divide(first(dt1.min_temp), (first(dt1.min_temp))))) * 100,
      2
    ) weekly_perc_change_min_temp,
    round(
      ((first(dt2.max_temp) - try_divide(first(dt1.max_temp), (first(dt1.max_temp))))) * 100,
      2
    ) weekly_perc_change_max_temp,
    round(
      ((first(dt2.avg_temp) - try_divide(first(dt1.avg_temp), (first(dt1.avg_temp))))) * 100,
      2
    ) weekly_perc_change_avg_temp
  from
    devices_containers_temps dt1
    join devices_containers_temps dt2 on dt1.device_id = dt2.device_id
  where
    dt1.recorded_date = (dt2.recorded_date + interval '7 day')
  group by
    dt1.container_id,
    dt1.recorded_date,
    dt1.year_month
)
select
  {{ dbt_utils.surrogate_key(['container_id', 'recorded_date']) }} as id,
  year_month,
  container_id,
  recorded_date,
  weekly_perc_change_avg_temp,
  weekly_perc_change_max_temp,
  weekly_perc_change_min_temp,
  case
    when abs(weekly_perc_change_min_temp) > 465
      and abs(weekly_perc_change_max_temp) > 39
      and abs(weekly_perc_change_avg_temp) > 18 then 3
    when abs(weekly_perc_change_max_temp) > 39 and abs(weekly_perc_change_min_temp) > 465 then 3
    when abs(weekly_perc_change_min_temp) between 389 and 465
      and abs(weekly_perc_change_max_temp) between 11 and 39
      and abs(weekly_perc_change_avg_temp) between 5 and 18 then 2
    when abs(weekly_perc_change_max_temp) between 11 and 39
      and abs(weekly_perc_change_min_temp) between 389 and 465 then 2
    when abs(weekly_perc_change_min_temp) < 389
      or abs(weekly_perc_change_max_temp) < 11
      or abs(weekly_perc_change_avg_temp) < 5 then 1
    else 1 --discuss with Andrew and Patrick....is this the best way to bucket this?
  end weekly_rating
from
  weekly_perc_changes
where
  weekly_perc_change_avg_temp between -1000 and 1000
  and weekly_perc_change_min_temp between -1000 and 1000
  and weekly_perc_change_max_temp between -1000 and 1000



