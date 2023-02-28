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

select * from renamed
