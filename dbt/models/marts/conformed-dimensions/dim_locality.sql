{{
    config(
        materialized='incremental',
        unique_key='locality_key',
        incremental_strategy='merge',
        tags=['conformed-dimensions', 'locality']
    )
}}

with
source as (
    select * from {{ source('locality', 'sat_locality') }}
    {% if is_incremental() %}
        where load_dts > (select max(load_dts) from {{ this }})
    {% endif %}
)

,renamed as (
    select
        locality_hk as locality_key
        ,country_name
        ,region_name
        ,subdivision_name
        ,city_name
        ,neighborhood_name
        ,locality_type
        ,load_dts
    from source
)

,ghost as (
    select
        0 as locality_key
        ,'Unknown' as country_name
        ,'Unknown' as region_name
        ,'Unknown' as subdivision_name
        ,'Unknown' as city_name
        ,'Unknown' as neighborhood_name
        ,'Unknown' as locality_type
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
