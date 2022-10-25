with null_disassociation as (
    select
        device_id,
        container_id,
        associated_at
    from
        {{ ref('device_container') }}
    where
        disassociated_at is null
),
set_id as (
select
    {{ dbt_utils.surrogate_key(['device_id', 'container_id']) }} as id,
    *
from
    null_disassociation),

deduplicated as (
select
    *,
    row_number() over (partition by device_id, container_id order by associated_at desc) as row_num
from
    set_id),

final as (
    select
        id, 
        device_id,
        container_id
    from
        deduplicated
    where
        row_num = 1
)

select * from final


