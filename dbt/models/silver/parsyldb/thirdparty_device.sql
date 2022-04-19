select
    * except(__as_of, __until)
from
    {{ source(env_schema('bronze'), 'thirdparty_device__history') }}
where
    __until is null
