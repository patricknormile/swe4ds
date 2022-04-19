 select 
    * except(id, device_id, nice_id, __as_of, __until),
    device_id id,
    id device_id_long,
    device_id device_id_med,
    nice_id device_id_short
from 
    {{ source(env_schema('bronze'), 'device__history') }}
where
    __until is null
    