{{
    config(
        materialized='incremental',
        unique_key='ais_movement_profile_key',
        incremental_strategy='merge',
        tags=['dimensions', 'insurance', 'ihs-markit']
    )
}}

with
source as (
  select
    *
  from
    {{ source('raw_vault', 't_lnk_ais_movement') }}
)

,filtered as (
  select
    *
  from
    source
  {% if is_incremental() %}
  where
    load_dts > (select max(load_dts) from {{ this }})
  {% endif %}
)

,renamed as (
  select
    -- metadata
    load_dts
    -- attributes
    ,coalesce(additional_info, 'Unknown') as additional_info
    ,coalesce(move_status, 'Unknown') as move_status
  from
    filtered
)

,surrogate_key as (
    select
        -- primary key
        xxhash64(concat(additional_info, '^^', move_status)) as ais_movement_profile_key
        , *
    from
        renamed
)

,deduplicated as (
    select
        ais_movement_profile_key
        ,additional_info
        ,move_status
        ,max(load_dts) as load_dts
    from
        surrogate_key
    group by 1,2,3
)

select * from deduplicated
