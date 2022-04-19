select
    * except(__as_of, __until)
from
    {{ source(env_schema('bronze'), 'user_role__history') }}
where
    __until is null
