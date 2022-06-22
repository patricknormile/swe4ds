select
    {{dbt_utils.star(from=source('prod_bronze', 'device_id_pool__history'), except=["__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'device_id_pool__history') }}
where
    __until is null
