{{
    config(
        materialized='incremental',
        unique_key='maritime_berth_key',
        incremental_strategy='merge',
        tags=['dimensions', 'insurance', 'ihs-markit']
    )
}}

with
keys as (
  select
    *
  from
    {{ source('raw_vault', 'hub_maritime_berth') }}
)

,filtered as (
  select
    *
  from
    keys
  {% if is_incremental() %}
  where
    load_dts > (select max(load_dts) from {{ this }})
  {% endif %}
)

,attributes as (
    select
        filtered.maritime_berth_hk
        ,filtered.berth_id
        ,coalesce(sat_berth_calls.berth_name, 'Unknown') as maritime_berth_name
        ,coalesce(sat_berth_calls.facility_type, 'Unknown') as maritime_berth_facility_type
        ,coalesce(sat_berth_calls.berth_type, 'Unknown') as maritime_berth_type
        ,coalesce(sat_berth_calls.latitude, 0) as maritime_berth_latitude
        ,coalesce(sat_berth_calls.longitude, 0) as maritime_berth_longitude
        ,sat_berth_calls.load_dts as load_dts
    from
        filtered
        left outer join {{ source('raw_vault', 'sat_maritime_berth_berth_calls') }} as sat_berth_calls using (maritime_berth_hk)
)

,renamed as (
    select
        maritime_berth_hk as maritime_berth_key
        ,berth_id
        ,maritime_berth_name
        ,maritime_berth_facility_type
        ,maritime_berth_type
        ,maritime_berth_latitude
        ,maritime_berth_longitude
        ,load_dts
    from
        attributes
)

,deduplicated as (
    select
        maritime_berth_key
        ,max_by(named_struct(
            'berth_id', berth_id
            ,'maritime_berth_name', maritime_berth_name
            ,'maritime_berth_facility_type', maritime_berth_facility_type
            ,'maritime_berth_type', maritime_berth_type
            ,'maritime_berth_latitude', maritime_berth_latitude
            ,'maritime_berth_longitude', maritime_berth_longitude
            ,'load_dts', load_dts
        ), load_dts) as latest
    from
        renamed
    group by 1
)

,flattened as (
    select
        maritime_berth_key
        ,latest.berth_id
        ,latest.maritime_berth_name
        ,latest.maritime_berth_facility_type
        ,latest.maritime_berth_type
        ,latest.maritime_berth_latitude
        ,latest.maritime_berth_longitude
        ,latest.load_dts
    from
        deduplicated
)

,ghost as (
    select
        0 as maritime_berth_key
        ,0 as berth_id
        ,'Unknown' as maritime_berth_name
        ,'Unknown' as maritime_berth_facility_type
        ,'Unknown' as maritime_berth_type
        ,0 as maritime_berth_latitude
        ,0 as maritime_berth_longitude
        ,0::timestamp as load_dts
)

,final as (
    select * from flattened
    {% if not is_incremental() %}
        union all
        select * from ghost
    {% endif %}
)

select * from final
