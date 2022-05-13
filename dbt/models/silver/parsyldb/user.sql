select
    * except(__as_of, __until)
from
    {{ source('prod_bronze', 'user__history') }}
where
    __until is null
