select
    * except(__as_of, __until)
from
    {{ source(env_schema('bronze'), 'product_profile__history') }}
where
    __until is null
