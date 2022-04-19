select
    * except(__as_of, __until)
from
    {{ source(env_schema('bronze'), 'group_type__history') }}
where
    __until is null
