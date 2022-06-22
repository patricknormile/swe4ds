select
    {{dbt_utils.star(from=source('prod_bronze', 'humidity_excursion__history'), except=["__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'humidity_excursion__history') }}
where
    __until is null
