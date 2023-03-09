{{
    config(
        materialized='incremental',
        unique_key='port_call_key',
        incremental_strategy='merge',
        tags=['facts', 'insurance', 'ihs-markit']
    )
}}

with
source as (
  select
    *
  from {{ source('raw_vault', 't_lnk_port_call') }}
)

,filtered as (
  select
    *
  from source
  {% if is_incremental() %}
  where
    load_dts > (select max(load_dts) from {{ this }})
  {% endif %}
)

,extra_keys as (
  select
    filtered.*
    ,lnk_locality.locality_hk
  from
    filtered
    left outer join {{ source('business_vault', 'lnk_locality_maritime_port') }} as lnk_locality using (maritime_port_hk)
)

,renamed as (
  select
    -- primary key
    port_call_hk as port_call_key
    -- metadata
    ,load_dts
    -- foreign keys
    ,xxhash64(concat(
        coalesce(destination, 'Unknown')
        ,'^^'
        ,coalesce(movement_type, 'Unknown')
        ,'^^'
        ,coalesce(movement_type_code, 'Unknown')
        ,'^^'
        ,coalesce(zone_name, 'Unknown')
    )) as port_call_profile_key
    ,coalesce(maritime_vessel_hk, 0) as maritime_vessel_key
    ,coalesce(maritime_port_hk, 0) as maritime_port_key
    ,coalesce(locality_hk, 0) as locality_key
    -- facts
    ,sail_date_full
    ,arrival_date_full
    ,eta
    ,departure_draught
    ,arrival_draught
    ,hours_in_port
  from
    extra_keys
)

select * from renamed

