select
    * except(__as_of, __until)
from
    {{ source('prod_bronze', 'insurance_policy__history') }}
where
    __until is null
