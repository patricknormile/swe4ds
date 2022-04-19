select
    id action_id,
    action_resolution_id
from
    {{ source(env_schema('bronze'), 'action__history') }}
lateral view
    explode(resolution_ids) exploded_resolution_ids as action_resolution_id
where
    __until is null
