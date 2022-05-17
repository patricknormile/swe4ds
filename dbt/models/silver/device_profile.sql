{{
    config(
        materialized=('incremental' if target.name == 'prod' else 'view'),
        partition_by=['year_month'],
        unique_key='id'
    )
}}
with storage_devs as (
  select
    distinct dd.device_id,
    dd.profile_id,
    dd.year_month
  from
    {{ref('device_data')}} dd
  where
    dd.device_id in (
      select
        device_id
      from
       {{ref('device_container')}}
    )
    and profile_id is not null
    and profile_id != ''
 {%- if is_incremental() %}
and
    recorded_at >= (select max(recorded_at) - interval '5' day from {{ this }})
    and year_month >= date_format((select max(recorded_at) - interval '5' day from {{ this }}), 'yyyyMM')
{%- endif %}
   
),
devs_profs as (
  select
    sd.device_id,
    sd.profile_id,
    pp.profile_type
  from
    storage_devs sd
    left join {{ref('product_profile')}} pp on sd.profile_id = pp.id
  where
    pp.profile_type is not null
),
company_info as (
  select distinct
    dp.device_id,
    dp.profile_type,
    dp.profile_id,
    dc.container_id,
    c.name
  from
    devs_profs dp
    join  {{ref('device_container')}} dc on dp.device_id = dc.device_id
    join  {{ref('container')}} cnt on dc.container_id = cnt.id
    join {{ref('company')}} c on cnt.company_id = c.id
)
select
  *,
  xxhash64(c.device_id, c.profile_id, c.container_id) as id
from
  company_info c

