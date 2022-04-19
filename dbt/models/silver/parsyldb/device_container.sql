select
    d.id device_id,
    container_id,
    dc.associated_at,
    dc.disassociated_at
from
    {{ source(env_schema('bronze'), 'device_container__history') }} dc
join
     {{ ref('device') }} d on dc.device_id = d.device_id_long
where
    dc.__until is null
