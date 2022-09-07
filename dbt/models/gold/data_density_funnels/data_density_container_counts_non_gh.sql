{{
    config(
        materialized=('table' if target.name == 'prod' else 'view'))
}}
with all_flags as (
  select
    cnt.id container_id,
    any(cnt.has_data) as has_data,
    any(l.latitude is not null) as has_location,
    any(dp.profile_type is not null and dp.profile_type != 'no profile recorded') as has_profile
  from
    {{ref('container')}} cnt
  left outer join {{ref('device_container')}} dc on cnt.id = dc.container_id
  left outer join {{ref('device_profile')}} dp on dc.device_id = dp.device_id
  left outer join {{ref('container_group')}} cg on cnt.id = cg.container_id
  left outer join {{ref('location')}} l on cg.location_id = l.id
  where
    cnt.created_at > '2018-01-01'
  group by
    cnt.id
),
fully_qualified as (
    select
        'fully_qualified' as qual_level,
        count(container_id) as asset_count
    from
        all_flags
    where
        has_data and
        has_location and 
        has_profile
),
all_minus_profile as (
    select
        'all_minus_profile' as qual_level,
        count(container_id) as asset_count
    from
        all_flags
    where
        has_data is true 
        and has_location is true
        and has_profile is false
),
all_minus_location as (
    select
        'all_minus_location' as qual_level,
        count(container_id) as asset_count
    from
        all_flags
    where
        has_data is true 
        and has_location is false
        and has_profile is true
),
all_minus_temps as (
    select
        'all_minus_temps' as qual_level,
        count(container_id) as asset_count
    from
        all_flags
    where
        has_data is false 
        and has_location is true
        and has_profile is true
),
raw_container_count as (
    select
        'raw_container_count' as qual_level,
        count(container_id) as asset_count
    from
        all_flags
)
select
    *
from
    fully_qualified
union
select
    *
from
    all_minus_profile
union
select
    *
from
    all_minus_location
union
select
    *
from
    all_minus_temps
union
select
    *
from
    raw_container_count
