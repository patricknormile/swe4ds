select
    * except(__as_of, __until)
from
    {{ source('prod_bronze', 'company_stakeholder__history') }}
where
    __until is null
