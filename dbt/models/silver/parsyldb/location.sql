with source as (
  select
    {{dbt_utils.star(from=source('prod_bronze', 'location__history'), except=["__as_of", "__until", "metadata", "coordinates"])}}
  from
    {{ source('prod_bronze', 'location__history') }}
  where
    __until is null
)

,renamed as (
  select
    *
    ,(`coordinates` : coordinates[0])::float as longitude
    ,(`coordinates` : coordinates[1])::float as latitude
    ,(`coordinates` : type ):: string as location_type
  from source
)

,locality as (
  select
    r.*,
    ,coalesce(h3_idx.locality_hk, '-') as locality_key
  from
    renamed as r
    left join {{ source('locale', 'idx_h3_r8') }} as h3_idx on h3_longlatash3(r.longitude, r.latitude, 8) = h3_idx.h3_cell_id
)

select * from locality
