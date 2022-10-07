/* This table provides excursion information for global health specific entities that have a nested structure
in their storage. For example, this table will hold excursion information for a container grouped with
other containers in a facility, and multiple facilities may be grouped dogether in a district, and multiple districts
may be grouped together in a region. Exact structure will vary from company to company. */
with gh_groups as (select
  c.name company_name,
  cp.company_id,
  cp.container_id,
  cp.container_name,
  cp.container_type,
  cp.container_description,
  cp.place1_name as group1_name,
  cp.place1_type as group1_type,
  cp.place1_description as group1_description,
  cp.place2_name as group2_name,
  cp.place2_type as group2_type,
  cp.place2_description as group2_description,
  cp.place3_name as group3_name,
  cp.place3_type as group3_type,
  cp.place3_description as group3_description,
  dc.device_id,
  te.exc_id,
  te.degree_minutes,
  te.polarity,
  te.severity,
  te.exc_start_date_time
from
  {{ ref('container_place') }} cp
  join {{ ref('device_container_latest') }} dc on cp.container_id = dc.container_id
  left join {{ ref('temperature_excursion') }} te on dc.device_id = te.device_id
  join {{ ref('company') }} c on cp.company_id = c.id
where
  cp.container_id in (
    select
      id
    from
      {{ ref('containers_non_carriers') }}
  ))

select distinct * from gh_groups
