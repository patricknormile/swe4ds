with base as (
  select
    {{dbt_utils.star(from=source('prod_bronze', 'location__history'), except=["__as_of", "__until", "metadata", "coordinates"])}},
    case
      when created_at::int = '2022-08-02 20:35:36.781'::timestamp::int then coords.x
      else coords.y
    end as longitude,
    case
      when created_at::int = '2022-08-02 20:35:36.781'::timestamp::int then coords.y
      else coords.x
    end as latitude,
    `coordinates` : type :: string location_type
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
