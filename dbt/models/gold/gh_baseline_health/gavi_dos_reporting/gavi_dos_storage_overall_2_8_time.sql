--This calculates the amount of time in the 2-8 range for each country involved in GAVI and DOS--how long they have spent in 2-8 range
--currently many countries will say they belong to GAVI and DOS--that is because they do. but this will not be the case once i designate specific devices to each project.
{{ config(materialized=('table' if target.name == 'prod' else 'view'), partion_by=('year_month' if target.name == 'prod' else None)) }}
with temp_range as (
  select
    company_name,
    company_id,
    country_grant,
    device_id,
    container_id,
    temperature,
    recorded_at,
    year_month,
    created_at,
    container_type,
    container_name,
    group1_name,
    group1_type,
    group2_id,
    group2_name,
    group2_type,
    group3_name,
    group3_type,
    (
      case
        when temperature between 2
        and 8 then 'in 2-8 range'
        when temperature < 2 then 'below 2 C'
        when temperature > 8 then 'above 8 C'
        else 'error'
      end
    ) temp_range
  from
    {{ref('gavi_dos_storage_temp_readings')}}
),
final as (
select
  company_name,
  company_id,
  country_grant,
  device_id,
  container_id,
  recorded_at,
  created_at,
  container_type,
  container_name,
  group1_name,
  group1_type,
  group2_id,
  group2_name,
  group2_type,
  group3_name,
  group3_type,
  temp_range,
  (count(temperature) * 10) /(count(distinct device_id)) mins_in_range,
  ((count(temperature) * 10) / 60) /(count(distinct device_id)) hours_in_range,
  ((count(temperature) * 10) / 1440) /(count(distinct device_id)) days_in_range
from
  temp_range
where temperature is not null
group by
  company_name,
  company_id,
  country_grant,
  device_id,
  container_id,
  recorded_at,
  created_at,
  container_type,
  container_name,
  group1_name,
  group1_type,
  group2_id,
  group2_name,
  group2_type,
  group3_name,
  group3_type,
  temp_range
order by
  days_in_range desc)

select distinct * from final
