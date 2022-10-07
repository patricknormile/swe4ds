with final as (
    select
        device_id,
        container_id
    from
        {{ ref('device_container') }}
    where
        disassociated_at is null
)

select
    {{ dbt_utils.surrogate_key(['device_id', 'container_id']) }} as id,
    *
from
    final
