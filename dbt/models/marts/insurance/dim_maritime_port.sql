{{
    config(
        materialized='incremental',
        unique_key='maritime_port_key',
        incremental_strategy='merge',
        tags=['dimensions', 'insurance', 'ihs-markit']
    )
}}

with
keys as (
  select
    *
  from
    {{ source('raw_vault', 'hub_maritime_port') }}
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
        filtered.maritime_port_hk
        ,filtered.port_id
        ,coalesce(sat_port_calls.port_name, sat_berth_calls.port_name, 'Unknown') as maritime_port_name
        ,coalesce(sat_port_calls.country, sat_berth_calls.country, 'Unknown') as maritime_port_country
        ,greatest(sat_port_calls.load_dts, sat_berth_calls.load_dts) as load_dts
    from
        filtered
    left outer join {{ source('raw_vault', 'sat_maritime_port_berth_calls') }} as sat_berth_calls using (maritime_port_hk)
    left outer join {{ source('raw_vault', 'sat_maritime_port_port_calls') }} as sat_port_calls using (maritime_port_hk)
)

,renamed as (
    select
        maritime_port_hk as maritime_port_key
        ,port_id
        ,maritime_port_name
        ,maritime_port_country
        ,load_dts
    from
        attributes
)

,deduplicated as (
    select
        maritime_port_key
        ,port_id
        ,load_dts
        ,max_by(named_struct(
             'maritime_port_name', maritime_port_name
            ,'maritime_port_country', maritime_port_country
        ), load_dts) as latest
    from
        renamed
    group by 1,2,3
)

,flattened as (
    select
        maritime_port_key
        ,port_id
        ,latest.maritime_port_name
        ,latest.maritime_port_country
        ,load_dts
    from
        deduplicated
)

,ghost as (
    select
        0 as maritime_port_key
        ,'NA' as port_id
        ,'Unknown' as maritime_port_name
        ,'Unknown' as maritime_port_country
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
