select
    * except(__as_of, __until)
from
    {{ source(env_schema('bronze'), 'monitoring_interval__history') }}
where
    __until is null
