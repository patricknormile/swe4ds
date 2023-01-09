with base as (
  select
    {{dbt_utils.star(from=source('prod_bronze', 'location__history'), except=["__as_of", "__until", "metadata", "coordinates"])}},
    coords.x as longitude,
    coords.y as latitude,
    `coordinates` : type :: string as location_type
  from
      {{ source('prod_bronze', 'location__history') }}
      inner join lateral (
        select
          (`coordinates` : coordinates[0])::float as x,
          (`coordinates` : coordinates[1])::float as y
      ) as coords
  where
    __until is null
)

select * from base
