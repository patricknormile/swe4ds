select
    {{dbt_utils.star(from=source('prod_bronze', 'gateway_ping__history'), except=["__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'gateway_ping__history') }}
where
    __until is null
