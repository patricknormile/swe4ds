/* This table provides temperature information for global health specific entities that have a nested structure
in their storage. For example, this table will hold excursion information for a container grouped with 
other containers in a facility, and multiple facilities may be grouped dogether in a district, and multiple districts
may be grouped together in a region. Exact structure will vary from company to company.

check w/matt on this--does it make sense to gather temp info this way and then roll it up in the gold tables at each level?  */
with gh_groups as (select
  c.name company_name,
  cg.company_id,
  cg.container_id,
  cg.container_name,
  cg.container_type,
  cg.container_description,
  cg.group1_name,
  cg.group1_id,
  cg.group1_type,
  cg.group1_description,
  cg.group2_name,
  cg.group2_id,
  cg.group2_type,
  cg.group2_description,
  cg.group3_name,
  cg.group3_id,
  cg.group3_type,
  cg.group3_description,
  dc.device_id,
  dt.temperature,
  dt.date_time
from
  {{ ref('container_group') }} cg
  join {{ ref('device_container') }} dc on cg.container_id = dc.container_id
 left join {{ ref('device_temp_time') }} dt on dc.device_id = dt.device_id
  join {{ ref('company') }} c on cg.company_id = c.id
where
  cg.container_id in (
    select
      id
    from
      {{ ref('containers_non_carriers') }}
  )
  and temperature is not null)

select distinct * from gh_groups
