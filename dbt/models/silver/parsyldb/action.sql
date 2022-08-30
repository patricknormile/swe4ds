select
    id,
    company_id,
    container_id,
    user_id,
    created_at,
    updated_at
from
    {{ source('prod_bronze', 'action__history') }}
where
    __until is null
order by
    id
