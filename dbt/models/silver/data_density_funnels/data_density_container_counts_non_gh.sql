{{
    config(
        materialized=('table' if target.name == 'prod' else 'view')
    )
}}
with fully_qualified as (
  select
    'fully_qualified' as qual_level,
    count(distinct cnt.id) as asset_count
  from
    {{ref('container')}} cnt
    join {{ref('device_container')}} dc on cnt.id = dc.container_id
    left join {{ref('device_profile')}} dp on dc.device_id = dp.device_id
    join {{ref('container_group')}} cg on cnt.id = cg.container_id
    left join {{ref('location')}} l on cg.location_id = l.id
    left join {{ref('device_data')}} dd on dc.device_id = dd.device_id
    left join {{ref('storage_scoring')}} ss on cnt.id = ss.container_id
  where
    cnt.company_id is not null
    and cnt.created_at > '2018-01-01'
    and (
      dp.profile_type is not null
      and dp.profile_type != 'no profile recorded'
    )
    and dd.has_temperature is true
    and ss.main_severity is not null
    and cg.location_id is not null
    and l.address_id is not null
),
all_minus_location as (
  select
    'all_minus_location' as qual_level,
    count(distinct cnt.id) as asset_count
  from
    {{ref('container')}} cnt
    join {{ref('device_container')}} dc on cnt.id = dc.container_id
    left join {{ref('device_profile')}} dp on dc.device_id = dp.device_id
    join {{ref('container_group')}} cg on cnt.id = cg.container_id
    left join {{ref('location')}} l on cg.location_id = l.id
    left join {{ref('device_data')}} dd on dc.device_id = dd.device_id
    left join {{ref('storage_scoring')}} ss on cnt.id = ss.container_id
  where
    cnt.company_id is not null
    and cnt.created_at > '2018-01-01'
    and (
      dp.profile_type is not null
      and dp.profile_type != 'no profile recorded'
    )
    and dd.has_temperature is true
    and ss.main_severity is not null
    and cg.location_id is null
    and l.address_id is null
),
all_minus_location_quality as (
  select
    'all_minus_location_quality' as qual_level,
    count(distinct cnt.id) as asset_count
  from
    {{ref('container')}} cnt
    join {{ref('device_container')}} dc on cnt.id = dc.container_id
    left join {{ref('device_profile')}} dp on dc.device_id = dp.device_id
    join {{ref('container_group')}} cg on cnt.id = cg.container_id
    left join {{ref('location')}} l on cg.location_id = l.id
    left join {{ref('device_data')}} dd on dc.device_id = dd.device_id
    left join {{ref('storage_scoring')}} ss on cnt.id = ss.container_id
  where
    cnt.company_id is not null
    and cnt.created_at > '2018-01-01'
    and (
      dp.profile_type is not null
      and dp.profile_type != 'no profile recorded'
    )
    and dd.has_temperature is true
    and ss.main_severity is null
    and cg.location_id is null
    and l.address_id is null
),
all_minus_location_quality_temp_band as (
  select
    'all_minus_location_quality_temp_band' as qual_level,
    count(distinct cnt.id) as asset_count
  from
    {{ref('container')}} cnt
    join {{ref('device_container')}} dc on cnt.id = dc.container_id
    left join {{ref('device_profile')}} dp on dc.device_id = dp.device_id
    join {{ref('container_group')}} cg on cnt.id = cg.container_id
    left join {{ref('location')}} l on cg.location_id = l.id
    left join {{ref('device_data')}} dd on dc.device_id = dd.device_id
    left join {{ref('storage_scoring')}} ss on cnt.id = ss.container_id
  where
    cnt.company_id is not null
    and cnt.created_at > '2018-01-01'
    and (
      dp.profile_type is null
      or dp.profile_type = 'no profile recorded'
    )
    and dd.has_temperature is true
    and ss.main_severity is null
    and cg.location_id is null
    and l.address_id is null
),
all_minus_location_quality_temp_band_has_data as (
  select
    'all_minus_location_quality_temp_band_has_data' as qual_level,
    count(distinct cnt.id) as asset_count
  from
    {{ref('container')}} cnt
    join {{ref('device_container')}} dc on cnt.id = dc.container_id
    left join {{ref('device_profile')}} dp on dc.device_id = dp.device_id
    join {{ref('container_group')}} cg on cnt.id = cg.container_id
    left join {{ref('location')}} l on cg.location_id = l.id
    left join {{ref('device_data')}} dd on dc.device_id = dd.device_id
    left join {{ref('storage_scoring')}} ss on cnt.id = ss.container_id
  where
    cnt.company_id is not null
    and cnt.created_at > '2018-01-01'
    and (
      dp.profile_type is null
      or dp.profile_type = 'no profile recorded'
    )
    and dd.has_temperature is false
    and ss.main_severity is null
    and cg.location_id is null
    and l.address_id is null
),
all_minus_location_quality_temp_band_has_data_created_at as (
  select
    'all_minus_location_quality_temp_band_has_data_created_at' as qual_level,
    count(distinct cnt.id) as asset_count
  from
    {{ref('container')}} cnt
    join {{ref('device_container')}} dc on cnt.id = dc.container_id
    left join {{ref('device_profile')}} dp on dc.device_id = dp.device_id
    join {{ref('container_group')}} cg on cnt.id = cg.container_id
    left join {{ref('location')}} l on cg.location_id = l.id
    left join {{ref('device_data')}} dd on dc.device_id = dd.device_id
    left join {{ref('storage_scoring')}} ss on cnt.id = ss.container_id
  where
    cnt.company_id is not null
    and (cnt.created_at < '2018-01-01' or cnt.created_at is null)
    and (
      dp.profile_type is null
      or dp.profile_type = 'no profile recorded'
    )
    and dd.has_temperature is false
    and ss.main_severity is null
    and cg.location_id is null
    and l.address_id is null
),
raw_container_id_count as (
  select
    'raw_container_id_count' as qual_level,
    count(distinct cnt.id) as asset_count
  from
    {{ref('container')}} cnt
)
select
  *
from
  fully_qualified
union
select
  *
from
  all_minus_location
union
select
  *
from
  all_minus_location_quality
union
select
  *
from
  all_minus_location_quality_temp_band
union
select
  *
from
  all_minus_location_quality_temp_band_has_data
union
select
  *
from
  all_minus_location_quality_temp_band_has_data_created_at
union
select
  *
from
  raw_container_id_count