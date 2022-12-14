{# First, select base columns to be used in shipment_unified, and add 'data_source' column. #}
with base_columns as (
    select
        Serial_Number,
        CT_number,
        conveyance,
        Origin,
        MAWB_No,
        Customer,
        start_time,
        end_time,
        pct_internal_below_range,
        pct_internal_above_range,
        'skycell' as data_source,
        'Cold Chain' as market
    from
        {{ ref('skycell_shipment') }}
),

{# Add surrogate key, goods category, and rename columns according to proposal spreadsheet #}
renamed as (
    select
        {{ dbt_utils.surrogate_key(['Serial_Number', 'CT_number', 'data_source'])}} row_id,
        conveyance as conveyance_1,
        Origin as origin,
        MAWB_No as air_waybill,
        Customer as company_name,
        start_time as departed_at,
        end_time as arrived_at,
        case
            when pct_internal_above_range > 0 or pct_internal_below_range > 0 then true else false
        end as had_excursion,
        data_source,
        market
    from
        base_columns
        
)

select * from renamed 
