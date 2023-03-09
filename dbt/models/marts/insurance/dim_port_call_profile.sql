{{
    config(
        materialized='incremental',
        unique_key='port_call_profile_key',
        incremental_strategy='merge',
        tags=['dimensions', 'insurance', 'ihs-markit']
    )
}}

with
source as (
  select
    *
  from
    {{ source('raw_vault', 't_lnk_port_call') }}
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
    ,coalesce(trim(destination), 'Unknown') as destination
    ,coalesce(trim(movement_type), 'Unknown') as movement_type_description
    ,coalesce(trim(movement_type_code), 'Unknown') as movement_type_code
    ,case movement_type_code
      when 'C' then 'Carriage'
      when 'A' then 'Anchorage'
      when 'T' then 'Transit'
    end as movement_type
    ,coalesce(trim(zone_name), 'Unknown') as zone_name
  from
    filtered
)

,surrogate_key as (
    select
        -- primary key
        xxhash64(concat(destination, '^^', movement_type_code, '^^', movement_type_description, '^^', zone_name)) as port_call_profile_key
        ,*
    from
        renamed
)

,deduplicated as (
    select
        port_call_profile_key
        ,destination
        ,movement_type
        ,movement_type_code
        ,movement_type_description
        ,zone_name
        ,max(load_dts) as load_dts
    from
        surrogate_key
    group by 1,2,3,4,5,6
)

select * from deduplicated
