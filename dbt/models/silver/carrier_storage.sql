


with t1 as (
    select
        s1.seg_id
        ,s1.seg_type
        ,s1.TRUModelNumber
        ,s1.SetpointTemp1 as max_set_temp
        ,s1.min_EventDateTimeUTC as start_date_time
        ,s1.max_EventDateTimeUTC as end_date_time
        ,s1.first_Latitude as latitude
        ,s1.first_Longitude as longitude
        ,s1.`address`
        ,s1.address['country'] as country
        ,s1.address['country_code'] as country_code
        ,s1.address['state'] as state_full
        ,s1.address['ISO3166-2-lvl4'] as state_iso3166
        ,s1.address['county'] as county
        ,s1.address['city'] as city
        ,s1.address['post_code'] as post_code
        ,s1.address['road'] as street
        ,s1.address['house_number'] as house_number
        ,s1.address['town'] as town
        ,s1.address['neighbourhood'] as neighbourhood        
        ,s1.length_hours
        ,s1.TempAlarm as has_temp_alarm
        --,'truck' as conveyance
        ,s2.model

    from {{ source('prod_bronze', 'carrier_agged_storage_with_location')}} s1
    left join {{source('prod_bronze', 'carrier_model_info')}} s2
        on s1.TRUModelNumber = s2.`index`
    where seg_type = 'st'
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