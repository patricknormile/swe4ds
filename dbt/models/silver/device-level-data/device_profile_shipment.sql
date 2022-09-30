{{
    config(
        materialized=('incremental' if target.name == 'prod' else 'view'),
        unique_key='id'
    )
}}
with shipment_devs as (
  select
    dd.device_id,
    dd.profile_id
  from
    {{ref('device_data')}} dd
  where
    dd.device_id in (
      select
        device_id
      from
       {{ref('shipment_device')}}
    )
    and coalesce(profile_id, '') <> ''
    {%- if is_incremental() %}
    and recorded_at >= (select max(recorded_at) - interval '5' day from {{ref('device_data')}})
    and year_month >= date_format((select max(recorded_at) - interval '5' day from {{ref('device_data')}}), 'yyyyMM')
    {%- endif %}
),
devs_profs as (
  select
    sd.device_id,
    sd.profile_id,
    pp.profile_type
  from
    shipment_devs sd
    left join {{ref('product_profile')}} pp on sd.profile_id = pp.id
  where
    pp.profile_type is not null
),
company_info as (
  select distinct
    dp.device_id,
    dp.profile_type,
    dp.profile_id,
    sd.shipment_id,
    c.name,
    c.market
  from
    devs_profs dp
    join {{ref('shipment_device')}} sd on dp.device_id = sd.device_id
    join {{ref('shipment')}} s on sd.shipment_id = s.id
    join {{ref('company')}} c on s.company_id = c.id
)
select
  *,
  {{ dbt_utils.surrogate_key(['c.device_id', 'c.profile_id', 'c.shipment_id']) }} as id
from
  company_info c

