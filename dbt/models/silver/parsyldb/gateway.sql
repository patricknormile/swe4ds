select
    * except(__as_of, __until)
from
    {{ source('prod_bronze', 'gateway__history') }}
where
    __until is null
