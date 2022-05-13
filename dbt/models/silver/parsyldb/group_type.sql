select
    * except(__as_of, __until)
from
    {{ source('prod_bronze', 'group_type__history') }}
where
    __until is null
