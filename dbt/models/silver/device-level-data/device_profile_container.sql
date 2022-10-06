with company_info as (
  select
    dp.device_id,
    dp.profile_type,
    dp.profile_id,
    dc.container_id,
    c.name,
    c.market
  from
    {{ ref('device_profile') }} as dp
    inner join {{ref('device_container')}} dc on dp.device_id = dc.device_id and dc.disassociated_at is null
    inner join {{ref('container')}} cnt on dc.container_id = cnt.id
    inner join {{ref('company')}} c on cnt.company_id = c.id
)
select
  {{ dbt_utils.surrogate_key(['device_id', 'profile_id', 'container_id']) }} as id,
  *
from
  company_info

