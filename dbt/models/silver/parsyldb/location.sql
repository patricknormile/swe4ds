with base as (select
  {{dbt_utils.star(from=source('prod_bronze', 'location__history'), relation_alias="l", except=["__as_of", "__until", "metadata", "coordinates"])}},
  `coordinates` : coordinates[0] :: float longitude,
  `coordinates` : coordinates[1] :: float latitude,
  `coordinates` : type :: string location_type
from
    {{ source('prod_bronze', 'location__history') }} l
where
  __until is null)

select distinct * from base
