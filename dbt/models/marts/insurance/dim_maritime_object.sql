{{
    config(
        materialized='incremental',
        unique_key='maritime_object_key',
        incremental_strategy='merge',
        tags=['dimensions', 'insurance', 'ihs-markit']
    )
}}

with
keys as (
  select
    *
  from
    {{ source('raw_vault', 'hub_maritime_object') }}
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

,renamed as (
    select
        maritime_object_hk as maritime_object_key
        ,mmsi
        ,load_dts
    from
        filtered
)

,ghost as (
    select
        0 as maritime_object_key
        ,0 as mmsi
        ,0::timestamp as load_dts
)

,final as (
    select * from renamed
    {% if not is_incremental() %}
        union all
        select * from ghost
    {% endif %}
)

select * from final
