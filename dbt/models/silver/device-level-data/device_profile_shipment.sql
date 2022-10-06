with company_info as (
  select
    dp.device_id,
    dp.profile_id,
    dp.profile_type,
    sd.shipment_id,
    c.name as company_name,
    c.market as company_market
  from
    {{ ref('device_profile') }} as dp
    inner join {{ref('shipment_device')}} sd on dp.device_id = sd.device_id
    inner join {{ref('shipment')}} s on sd.shipment_id = s.id
    inner join {{ref('company')}} c on s.company_id = c.id
)
select
  {{ dbt_utils.surrogate_key(['c.device_id', 'c.profile_id', 'c.shipment_id']) }} as id,
  *
from
  company_info c

