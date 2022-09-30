with dfh as (
    SELECT
        row_number() over (PARTITION BY device_id order by arrived_at desc) as row_num,
        device_id,
        arrived_at,
        set_at_fulfillment,
        group_id place_id
    FROM {{ref('device_facility_history')}}
)
select device_id, arrived_at, set_at_fulfillment, place_id from dfh where row_num = 1
