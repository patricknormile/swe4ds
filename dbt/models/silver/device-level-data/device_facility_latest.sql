with dfh as (
    select
        row_number() over (partition by device_id order by arrived_at desc) as row_num,
        device_id,
        arrived_at,
        set_at_fulfillment,
        place_id
    from {{ref('device_facility_history')}}
)
select
    device_id,
    arrived_at,
    set_at_fulfillment,
    place_id
from
    dfh
where
    row_num = 1
