
with ts_agg as (
    select 
        `CT-Number` as CT_number
        ,Serial_Number
        ,min(Measurement_Timestamp) as start_time
        ,min(Measurement_Timestamp) as end_time
        ,cast(right(split(first(Temperature_Range), ',')[0], length(split(first(Temperature_Range), ',')[0])-1) as float) as temp_range_low
        ,cast(left(split(first(Temperature_Range), ',')[1], length(split(first(Temperature_Range), ',')[1])-1) as float) as temp_range_high
    from {{ source('prod_bronze', 'skycell_shipment_details')}}
    group by
        `CT-Number`
        ,Serial_Number
),
ts_info as (
    select 
        `CT-Number` as CT_number
        ,Serial_Number
        ,`Type` 
        ,Origin
        ,IATA_Origin
        ,IATA_Destination
        ,AirLine_Name
        ,MAWB_No
        ,Pharma_Company
        ,Customer
    from {{ source('prod_bronze', 'skycell_shipment_additionalinfo')}}
), ts_summary as (
    select
        `CT-Number` as CT_number
        ,Serial_Number
        ,Measurement_Timestamp_Count
        ,pct_internal_below_range
        ,pct_internal_within_range
        ,pct_internal_above_range
    from {{source('prod_bronze','skycell_shipment_summary')}}
)

select 
    ts_info.CT_number
    ,ts_info.Serial_Number
    ,ts_info.`Type`
    ,'air' as conveyance
    ,ts_info.Origin
    ,ts_info.IATA_Origin
    ,ts_info.IATA_Destination
    ,ts_info.AirLine_Name
    ,ts_info.MAWB_No
    ,ts_info.Pharma_Company
    ,ts_info.Customer    
    ,ts_agg.start_time
    ,ts_agg.end_time
    ,ts_agg.temp_range_low
    ,ts_agg.temp_range_high
    ,ts_summary.Measurement_Timestamp_Count
    ,ts_summary.pct_internal_below_range
    ,ts_summary.pct_internal_within_range
    ,ts_summary.pct_internal_above_range
from ts_info 
left join ts_agg
    on ts_info.CT_number = ts_agg.CT_number
    and ts_info.Serial_Number = ts_agg.Serial_number
left join ts_summary
    on ts_info.CT_number = ts_summary.CT_number
    and ts_info.Serial_Number = ts_summary.Serial_Number

