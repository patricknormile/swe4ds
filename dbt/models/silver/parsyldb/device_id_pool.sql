select
    * except(__as_of, __until)
from
    {{ source('prod_bronze', 'device_id_pool__history') }}
where
    __until is null
