select
    {{dbt_utils.star(from=source('prod_bronze', 'hierarchy_level__history'), except=["__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'hierarchy_level__history') }}
where
    __until is null
