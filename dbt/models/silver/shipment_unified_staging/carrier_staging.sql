{# First, select base columns to be used in shipment_unified, and add 'data_source' column. #}
with base_columns as (
    select
        seg_id,
        start_date_time,
        end_date_time,
        start_latitude,
        start_longitude,
        end_latitude,
        end_longitude,
        start_address,
        start_country,
        start_country_code,
        start_state_full,
        start_state_iso3166,
        start_county,
        start_city,
        start_post_code,
        start_street,
        start_house_number,
        start_town,
        start_neighbourhood,
        end_address,
        end_country,
        end_country_code,
        end_state_full,
        end_state_iso3166,
        end_county,
        end_city,
        end_post_code,
        end_street,
        end_house_number,
        end_town,
        end_neighbourhood,
        length_hours,
        has_temp_alarm,
        conveyance,
        model,
        'carrier' as data_source
    from
        {{ ref('carrier_shipments') }}
),
{# Add surrogate key, goods category, and rename columns according to proposal spreadsheet #}
renamed as (
    select
        {{ dbt_utils.surrogate_key(['seg_id', 'data_source'])}} row_id,
        start_date_time as departed_at,
        end_date_time as arrived_at,
        start_latitude as origin_lat,
        start_longitude as origin_lon,
        end_latitude as destination_lat,
        end_longitude as destination_lon,
        start_address as origin_street_address,
        start_country as origin_country,
        start_country_code as origin_country_code,
        start_state_full as origin_subdivision_full,
        start_state_iso3166 as origin_subdivision_code,
        start_county as origin_county,
        start_city as origin_locality,
        start_post_code as origin_postal_code,
        start_street as origin_street,
        start_house_number as origin_house_no,
        start_town as origin_town,
        start_neighbourhood as origin_neighborhood,
        end_address as destination_street_address,
        end_country as destination_country,
        end_country_code as destination_country_code,
        end_state_full as destination_subdivision_full,
        end_state_iso3166 as destination_subdivision_code,
        end_county as destination_county,
        end_city as destination_locality,
        end_post_code as destination_postal_code,
        end_street as destination_street,
        end_house_number as destination_house_no,
        end_town as destination_town,
        end_neighbourhood as destination_neighborhood,
        length_hours as duration_hours,
        case 
            when has_temp_alarm = 1 then true else false
        end as had_excursion,
        conveyance as conveyance_1,
        model as conveyance_model,
        data_source 
    from
        base_columns
)

select * from renamed 
