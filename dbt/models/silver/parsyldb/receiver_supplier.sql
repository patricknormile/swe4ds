select
    * except(__as_of, __until)
from
    {{ source(env_schema('bronze'), 'receiver_supplier__history') }}
where
    __until is null
