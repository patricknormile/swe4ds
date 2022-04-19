select
    * except(__as_of, __until)
from
    {{ source(env_schema('bronze'), 'gateway_ping__history') }}
where
    __until is null
