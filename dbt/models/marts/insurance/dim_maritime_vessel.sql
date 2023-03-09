{{
    config(
        materialized='incremental',
        unique_key='maritime_vessel_key',
        incremental_strategy='merge',
        tags=['dimensions', 'insurance', 'ihs-markit']
    )
}}

with
keys as (
  select
    *
  from
    {{ source('raw_vault', 'hub_maritime_vessel') }}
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
        filtered.maritime_vessel_hk
        ,filtered.imo
        ,coalesce(sat_ais.ship_name, sat_port_calls.ship_name, sat_berth_calls.ship_name, 'Unknown') as maritime_vessel_name
        ,coalesce(sat_berth_calls.ship_type_level_5, sat_ais.ship_type, sat_port_calls.ship_type, 'Unknown') as maritime_vessel_type
        ,coalesce(sat_ais.call_sign, 'Unknown') as maritime_vessel_call_sign
        ,coalesce(sat_ais.length, -1) as maritime_vessel_length
        ,coalesce(sat_ais.beam, -1) as maritime_vessel_beam
        ,greatest(sat_ais.load_dts, sat_port_calls.load_dts, sat_berth_calls.load_dts) as load_dts
    from
        filtered
    left outer join {{ source('raw_vault', 'sat_maritime_vessel_ais') }} as sat_ais using (maritime_vessel_hk)
    left outer join {{ source('raw_vault', 'sat_maritime_vessel_berth_calls') }} as sat_berth_calls using (maritime_vessel_hk)
    left outer join {{ source('raw_vault', 'sat_maritime_vessel_port_calls') }} as sat_port_calls using (maritime_vessel_hk)
)

,renamed as (
    select
        maritime_vessel_hk as maritime_vessel_key
        ,imo
        ,trim(maritime_vessel_name) as maritime_vessel_name
        ,trim(maritime_vessel_type) as maritime_vessel_type
        ,trim(maritime_vessel_call_sign) as maritime_vessel_call_sign
        ,trim(maritime_vessel_length) as maritime_vessel_length
        ,trim(maritime_vessel_beam) as maritime_vessel_beam
        ,load_dts
    from
        attributes
)

,deduplicated as (
    select
        maritime_vessel_key
        ,imo
        ,load_dts
        ,max_by(named_struct(
             'maritime_vessel_name', maritime_vessel_name
            ,'maritime_vessel_type', maritime_vessel_type
            ,'maritime_vessel_call_sign', maritime_vessel_call_sign
            ,'maritime_vessel_length', maritime_vessel_length
            ,'maritime_vessel_beam', maritime_vessel_beam
        ), load_dts) as latest
    from
        renamed
    group by 1,2,3
)

,flattened as (
    select
        maritime_vessel_key
        ,imo
        ,latest.maritime_vessel_name
        ,latest.maritime_vessel_type
        ,latest.maritime_vessel_call_sign
        ,latest.maritime_vessel_length
        ,latest.maritime_vessel_beam
        ,load_dts
    from
        deduplicated
)

,ghost as (
    select
        0 as maritime_vessel_key
        ,0 as imo
        ,'Unknown' as maritime_vessel_name
        ,'Unknown' as maritime_vessel_type
        ,'Unknown' as maritime_vessel_call_sign
        ,-1 as maritime_vessel_length
        ,-1 as maritime_vessel_beam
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
