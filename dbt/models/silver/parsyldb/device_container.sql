select
    d.id device_id,
    -- c.id container_id,
    dc.container_id,
    dc.associated_at,
    dc.disassociated_at
from
    {{ source(env_schema('bronze'), 'device_container__history') }} dc
    inner join {{ref('device')}} d on dc.device_id = d.device_id_long
    -- inner join {{ref('container')}} c on dc.container_id = c.id
where
    dc.__until is null
