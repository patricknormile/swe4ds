select
    {{dbt_utils.star(from=source('prod_bronze', 'receiver_supplier__history'), except=["__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'receiver_supplier__history') }}
where
    __until is null
