select
    * except(__as_of, __until)
from
    {{ source('prod_bronze', 'humidity_excursion__history') }}
where
    __until is null
