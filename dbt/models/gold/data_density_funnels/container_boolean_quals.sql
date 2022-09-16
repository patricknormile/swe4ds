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
  from
    {{ref('container')}} cnt
    left outer join {{ref('device_container')}} dc on cnt.id = dc.container_id
    left outer join {{ref('device_profile')}} dp on dc.device_id = dp.device_id
    left outer join {{ref('container_place')}} cp on cnt.id = cp.container_id
    left outer join {{ref('location')}} l on cp.location_id = l.id
  where
    cnt.created_at > '2018-01-01'
  group by
    cnt.id
