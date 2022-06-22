select
    {{dbt_utils.star(from=source('prod_bronze', 'shipment_segment__history'), except=["__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'shipment_segment__history') }}
where
    __until is null
