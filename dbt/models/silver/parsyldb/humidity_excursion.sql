select
    * except(__as_of, __until)
from
    {{ source(env_schema('bronze'), 'humidity_excursion__history') }}
where
    __until is null
