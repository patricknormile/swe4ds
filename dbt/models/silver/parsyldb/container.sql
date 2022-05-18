select
    ch.* except(properties, __as_of, __until),
    (properties : type)::string type,
    lower((properties : type)::string) type_normalized,
    (properties : serial)::string serial,
    (properties : powerSource)::string power_source,
    (properties : make)::string make,
    (properties : model)::string model,
    cl.container_commodity,
    cl.container_location
from
    {{ source('prod_bronze', 'container__history') }} ch
left join
    {{ source('prod_bronze', 'container_commodity_location')}} cl on ch.id = cl.container_id
where
    __until is null
    and ch.company_id not in (select id from {{ source('prod_bronze', 'test_company_id') }})

