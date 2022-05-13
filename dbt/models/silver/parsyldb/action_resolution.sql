select
    * except(__as_of, __until)
from
    {{ source('prod_bronze', 'action_resolution__history') }}
where
    __until is null
