select
    id action_id,
    action_cause_id
from
    {{ source(env_schema('bronze'), 'action__history') }}
lateral view
    explode(cause_ids) exploded_cause_ids as action_cause_id
where
    __until is null
