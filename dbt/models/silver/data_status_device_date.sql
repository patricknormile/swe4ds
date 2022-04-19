with device_check_inner as (
        select 
            dt.device_id,
            dt.date_time,
            dt.temperature,
            case
                when dt.temperature is null then 0
            else 1
            end as data_offload   
        from
            {{ ref('device_temp_time') }} dt)

select
    dc.device_id,
    dc.date_time,
    max(dc.temperature) temperature,
    max(dc.data_offload) data_offload
from
    device_check_inner dc
group by
    dc.device_id,
    dc.date_time
order by
    dc.device_id
-- this table now answers the following question: 
-- for a unique device on a given day, was data offloaded? 
--------i.e., was there non-null temp data in the data lake for a given unique device on a given, single day? 
