with device_check_inner as (
    select
        dt.device_id,
        dt.date_time,
        dt.year_month,
        dt.temperature,
        case
            when dt.temperature is null then 0
        else 1
        end as data_offload
    from
        {{ ref('device_temp_time') }} dt
)

select
    dc.device_id,
    dc.date_time,
    dc.year_month,
    max(dc.temperature) temperature,
    max(dc.data_offload) data_offload
from
    device_check_inner dc
group by
    dc.device_id,
    dc.date_time,
    dc.year_month
order by
    dc.device_id
