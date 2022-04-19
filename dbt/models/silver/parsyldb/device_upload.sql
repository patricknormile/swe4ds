select
    * except(__as_of, __until)
from
    {{ source(env_schema('bronze'), 'device_upload__history') }}
where
    __until is null
