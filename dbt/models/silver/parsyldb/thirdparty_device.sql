select
    {{dbt_utils.star(from=source('prod_bronze', 'thirdparty_device__history'), except=["__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'thirdparty_device__history') }}
where
    __until is null
