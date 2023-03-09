{{
    config(
        materialized='incremental',
        unique_key='maritime_terminal_key',
        incremental_strategy='merge',
        tags=['dimensions', 'insurance', 'ihs-markit']
    )
}}

with
keys as (
  select
    *
  from
    {{ source('raw_vault', 'hub_maritime_terminal') }}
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
        filtered.maritime_terminal_hk
        ,filtered.terminal_id
        ,coalesce(sat_berth_calls.terminal_name, 'Unknown') as maritime_terminal_name
        ,coalesce(sat_berth_calls.terminal_operator, 'Unknown') as maritime_terminal_operator
        ,sat_berth_calls.load_dts as load_dts
    from
        filtered
    left outer join {{ source('raw_vault', 'sat_maritime_terminal_berth_calls') }} as sat_berth_calls using (maritime_terminal_hk)
)

,renamed as (
    select
        maritime_terminal_hk as maritime_terminal_key
        ,terminal_id
        ,maritime_terminal_name
        ,maritime_terminal_operator
        ,load_dts
    from
        attributes
)

,deduplicated as (
    select
        maritime_terminal_key
        ,max_by(named_struct(
            'terminal_id', terminal_id
            ,'maritime_terminal_name', maritime_terminal_name
            ,'maritime_terminal_operator', maritime_terminal_operator
            ,'load_dts', load_dts
        ), load_dts) as latest
    from renamed
    group by 1
)

,flattened as (
    select
        maritime_terminal_key
        ,latest.terminal_id
        ,latest.maritime_terminal_name
        ,latest.maritime_terminal_operator
        ,latest.load_dts
    from deduplicated
)

,ghost as (
    select
        0 as maritime_terminal_key
        ,0 as terminal_id
        ,'Unknown' as maritime_terminal_name
        ,'Unknown' as maritime_terminal_operator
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
