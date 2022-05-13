select
    * except(__as_of, __until)
from
    {{ source('prod_bronze', 'group__history') }}
where
    __until is null
