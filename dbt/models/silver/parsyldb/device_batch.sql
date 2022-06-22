select
    {{dbt_utils.star(from=source('prod_bronze', 'device_batch__history'), except=["__as_of", "__until"])}},
    (metadata : battery : capacity)::int as battery_capacity,
    (metadata : battery : voltage)::int as battery_voltage,
    (metadata : battery : description)::string as battery_description,
    (metadata : storage : capacity)::int as storage_capacity,
    (metadata : storage : description)::string as storage_description
from
    {{ source('prod_bronze', 'device_batch__history') }}
where
    __until is null
