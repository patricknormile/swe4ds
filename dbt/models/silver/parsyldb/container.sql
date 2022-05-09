select
    * except(properties, __as_of, __until),
    (properties : type)::string type,
    lower((properties : type)::string) type_normalized,
    (properties : serial)::string serial,
    (properties : powerSource)::string power_source,
    (properties : make)::string make,
    (properties : model)::string model
from
    {{ source(env_schema('bronze'), 'container__history') }}
where
    __until is null
    and company_id not in (select id from {{ source(env_schema('bronze'), 'test_company_id') }})
