select
    * except(__as_of, __until)
from
    {{ source('prod_bronze', 'insured_value__history') }}
where
    __until is null
