 select
    d.* except(d.id, d.device_id, d.nice_id, d.__as_of, d.__until),
    d.device_id as id,
    d.id as device_id_long,
    d.device_id as device_id_med,
    d.nice_id as device_id_short,
    b.batch,
    b.hardware_revision,
    b.description,
    b.manufacturer,
    b.version,
    case b.model when '' then 'Trek Unknown' else b.model end as model,
    b.make,
    b.type
from
    {{ source('prod_bronze', 'device__history') }} as d
    join {{ ref('device_batch')}} b on d.batch_id = b.id
where
    d.__until is null
