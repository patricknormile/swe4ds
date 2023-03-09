{{
    config(
        materialized='incremental',
        unique_key='berth_call_key',
        incremental_strategy='merge',
        tags=['facts', 'insurance', 'ihs-markit']
    )
}}

with
source as (
  select
    *
  from {{ source('raw_vault', 't_lnk_berth_call') }}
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
    left outer join {{ source('business_vault', 'lnk_locality_maritime_berth') }} as lnk_locality using (maritime_berth_hk)
)

,renamed as (
  select
    -- primary key
    berth_call_hk as berth_call_key
    -- metadata
    ,load_dts
    -- foreign keys
    ,coalesce(maritime_object_hk, 0) as maritime_object_key
    ,coalesce(maritime_vessel_hk, 0) as maritime_vessel_key
    ,coalesce(maritime_port_hk, 0) as maritime_port_key
    ,coalesce(maritime_terminal_hk, 0) as maritime_terminal_key
    ,coalesce(maritime_berth_hk, 0) as maritime_berth_key
    ,coalesce(locality_hk, 0) as locality_key
    -- facts
    ,arrival_date
    ,departure_date
    ,arrival_draught
    ,departure_draught
    ,maximum_draught
    ,dead_weight
    ,gross_tonnage
    ,teu
  from
    extra_keys
)

select * from renamed

