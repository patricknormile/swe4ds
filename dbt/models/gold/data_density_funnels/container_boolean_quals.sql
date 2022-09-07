{{
    config(
        materialized=('table' if target.name == 'prod' else 'view'))
}}
  select
    cnt.id container_id,
    any(cnt.has_data) as has_data,
    any(cnt.make is not null) as has_make,
    any(cnt.model is not null) as has_model,
    any(l.latitude is not null) as has_location,
    any(dp.profile_type is not null and dp.profile_type != 'no profile recorded') as has_profile
    -- ... more flags
  from
    {{ref('container')}} cnt
  left outer join {{ref('device_container')}} dc on cnt.id = dc.container_id
  left outer join {{ref('device_profile')}} dp on dc.device_id = dp.device_id
  left outer join {{ref('container_group')}} cg on cnt.id = cg.container_id
  left outer join {{ref('location')}} l on cg.location_id = l.id
    -- left outer join all tables needed to calculate all flags.
  where
    cnt.created_at > '2018-01-01'
  group by
    cnt.id