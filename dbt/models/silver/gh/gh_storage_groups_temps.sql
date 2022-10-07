/* This table provides temperature information for global health specific entities that have a nested structure
in their storage. For example, this table will hold excursion information for a container grouped with
other containers in a facility, and multiple facilities may be grouped dogether in a district, and multiple districts
may be grouped together in a region. Exact structure will vary from company to company.

check w/matt on this--does it make sense to gather temp info this way and then roll it up in the gold tables at each level?  */
with gh_groups as (
  select
    c.name company_name,
    cp.company_id,
    cp.container_id,
    cp.container_name,
    cp.container_type,
    cp.container_description,
    cp.place1_name as group1_name,
    cp.place1_id as group1_id,
    cp.place1_type as group1_type,
    cp.place1_description as group1_description,
    cp.place2_name as group2_name,
    cp.place2_id as group2_id,
    cp.place2_type as group2_type,
    cp.place2_description as group2_description,
    cp.place3_name as group3_name,
    cp.place3_id as group3_id,
    cp.place3_type as group3_type,
    cp.place3_description as group3_description,
    dc.device_id,
    dd.temperature,
    dd.recorded_at
  from
    {{ ref('container_place') }} cp
    join {{ ref('device_container_latest') }} dc on cp.container_id = dc.container_id
    left join {{ ref('device_data') }} dd on dc.device_id = dd.device_id
    join {{ ref('company') }} c on cp.company_id = c.id
  where
    cp.container_id in (
      select
        id
      from
        {{ ref('containers_non_carriers') }}
    )
    and temperature is not null
)

select distinct * from gh_groups
