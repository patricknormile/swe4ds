/* bronze carrier shipments to silver carrier shipments */
/* schema very different from parsyl shipments table */

-- version 1. simple version
/* OKR
Shipments must have
    _x_ Accurate start & stop
    _x_ Origin & destination (lat-long), not text based location - ESRI for reverse geocoding (in future) (post-GIS for US)
    _?_ Commodity OR ideal temperature band (no commodity, set point temp (upper bound temp))
    _?_ A quality outcome indicator (if it went outside temp band, or for how long)
    _x_ Mode of conveyance (always truck)
Quality outcome indicators include, but are not limited to
    ___ Claim status 
    _x_ Excursion status 
*/


/*
select
    seg_id
    ,seg_type
    ,SetpointTemp1
    ,min_EventDateTimeUTC as start_date_time
    ,max_EventDateTimeUTC as end_date_time
    ,first_Latitude as start_latitude
    ,first_Longitude as start_longitude
    ,last_Latitude as end_latitude
    ,last_Longitude as end_longitude
    ,length_hours
    ,TempAlarm as has_temp_alarm
    ,'truck' as conveyance
from {{ source('prod_bronze', 'carrier_agged_shipments')}}
where seg_type in ('sh','st')
*/
-- version 2. a little more complex w/ calculated field from time series

with t1 as (
    select
        s1.seg_id
        ,s1.seg_type
        ,s1.TRUModelNumber
        ,s1.SetpointTemp1 as max_set_temp
        ,s1.min_EventDateTimeUTC as start_date_time
        ,s1.max_EventDateTimeUTC as end_date_time
        ,s1.first_Latitude as start_latitude
        ,s1.first_Longitude as start_longitude
        ,s1.last_Latitude as end_latitude
        ,s1.last_Longitude as end_longitude
        ,s1.start_address
        ,s1.end_address
        ,s1.length_hours
        ,s1.TempAlarm as has_temp_alarm
        ,'truck' as conveyance
        ,s2.model
    from {{ source('prod_bronze', 'carrier_agged_shipment_with_location')}} s1
    left join {{source('prod_bronze', 'carrier_model_info')}} s2
        on s1.TRUModelNumber = s2.`index`
    where seg_type = 'sh'
), t2 as (
    select 
    seg_id
    ,sum(case when AlarmCodeTemp = 1 then `lag` else 0 end) / (60*60) as temp_alarm_duration
    from {{ source('prod_bronze', 'carrier_raw_ts')}}
    group by seg_id
)
select 
    t1.*
    ,t2.temp_alarm_duration
    ,t2.temp_alarm_duration / t1.length_hours as temperature_abuse_percentage
from t1 
inner join t2
    on t1.seg_id = t2.seg_id
