{{
    config(
        materialized='incremental',
        unique_key='ais_movement_key',
        incremental_strategy='merge',
        tags=['facts', 'insurance', 'ihs-markit']
    )
}}

with
source as (
  select
    *
  from {{ source('raw_vault', 't_lnk_ais_movement') }}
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

,renamed as (
  select
    -- primary key
    ais_movement_hk as ais_movement_key
    -- metadata
    ,load_dts
    -- foreign keys
    ,xxhash64(concat(
      coalesce(additional_info, 'Unknown')
      , '^^'
      ,coalesce(move_status, 'Unknown')
    )) as ais_movement_profile_key
    ,coalesce(maritime_object_hk, 0) as maritime_object_key
    ,coalesce(maritime_vessel_hk, 0) as maritime_vessel_key
    -- TODO: Include the following line once we have UN/LOCODE data.
    -- ,coalesce(destination_hk, 0) as destination_key
    ,coalesce(locality_hk, 0) as locality_key
    -- facts
    ,longitude
    ,latitude
    ,draught
    ,speed
    ,heading
    ,movement_date_time
    ,eta
  from
    filtered
)

select * from renamed

