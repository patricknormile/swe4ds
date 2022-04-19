select
    * except(__as_of, __until)
from
    {{ source(env_schema('bronze'), 'device_batch__history') }}
where
    __until is null
