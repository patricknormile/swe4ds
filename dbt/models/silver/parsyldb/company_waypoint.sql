select
    * except(__as_of, __until)
from
    {{ source(env_schema('bronze'), 'company_waypoint__history') }}
where
    __until is null
