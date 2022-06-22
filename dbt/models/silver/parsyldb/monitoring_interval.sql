select
    {{dbt_utils.star(from=source('prod_bronze', 'monitoring_interval__history'), except=["__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'monitoring_interval__history') }}
where
    __until is null
