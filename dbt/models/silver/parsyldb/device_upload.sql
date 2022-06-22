select
    {{dbt_utils.star(from=source('prod_bronze', 'device_upload__history'), except=["__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'device_upload__history') }}
where
    __until is null
