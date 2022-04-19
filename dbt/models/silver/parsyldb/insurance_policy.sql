select
    * except(__as_of, __until)
from
    {{ source(env_schema('bronze'), 'insurance_policy__history') }}
where
    __until is null
