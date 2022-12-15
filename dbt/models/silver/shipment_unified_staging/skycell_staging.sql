{# First, select base columns to be used in shipment_unified, and add 'data_source' column. #}
with base_columns as (
    select
        Serial_Number,
        CT_number,
        conveyance,
        Origin,
        IATA_Origin,
        IATA_Destination,
        MAWB_No,
        Customer,
        start_time,
        end_time,
        pct_internal_below_range,
        pct_internal_above_range,
        'skycell' as data_source,
        'Cold Chain' as market,
        'Medical Supplies' as goods_category_cleaned
    from
        {{ ref('skycell_shipment') }}
),

{# Add surrogate key, goods category, and rename columns according to proposal spreadsheet #}
renamed as (
    select
        {{ dbt_utils.surrogate_key(['Serial_Number', 'CT_number', 'data_source'])}} row_id,
        conveyance as conveyance_1,
        Origin as origin,
        IATA_Origin as origin_airport_code,
        IATA_Destination as destination_airport_code,
        MAWB_No as air_waybill,
        Customer as company_name,
        start_time as departed_at,
        end_time as arrived_at,
        case
            when pct_internal_above_range > 0 or pct_internal_below_range > 0 then true else false
        end as had_excursion,
        data_source,
        market,
        goods_category_cleaned
    from
        base_columns
        
),

renamed_with_countries as (
    select
        *,
        case
            when origin_airport_code = 'AMS' then 'Mexico'
            when origin_airport_code = 'ATL' then 'USA'
            when origin_airport_code = 'BRU' then 'Belgium'
            when origin_airport_code = 'BSL' then 'France'
            when origin_airport_code = 'CDG' then 'France'
            when origin_airport_code = 'DFW' then 'USA'
            when origin_airport_code = 'DUS' then 'Germany'
            when origin_airport_code = 'EWR' then 'USA'
            when origin_airport_code = 'FCO' then 'Italy'
            when origin_airport_code = 'FMO' then 'Germany'
            when origin_airport_code = 'FRA' then 'Germany'
            when origin_airport_code = 'IAD' then 'USA'
            when origin_airport_code = 'IAH' then 'USA'
            when origin_airport_code = 'ICN' then 'South Korea'
            when origin_airport_code = 'JFK' then 'USA'
            when origin_airport_code = 'KIX' then 'Japan'
            when origin_airport_code = 'KTW' then 'Poland'
            when origin_airport_code = 'LHR' then 'UK'
            when origin_airport_code = 'LNZ' then 'Austria'
            when origin_airport_code = 'LUX' then 'Luxembourg'
            when origin_airport_code = 'MAD' then 'Spain'
            when origin_airport_code = 'MEL' then 'Australia'
            when origin_airport_code = 'MHG' then 'Germany'
            when origin_airport_code = 'MIA' then 'USA'
            when origin_airport_code = 'MXP' then 'Italy'
            when origin_airport_code = 'NRT' then 'Japan'
            when origin_airport_code = 'ORD' then 'USA'
            when origin_airport_code = 'PHL' then 'USA'
            when origin_airport_code = 'POZ' then 'Poland'
            when origin_airport_code = 'PVG' then 'China'
            when origin_airport_code = 'SEA' then 'USA'
            when origin_airport_code = 'SIN' then 'Singapore'
            when origin_airport_code = 'STR' then 'Germany'
            when origin_airport_code = 'SWK' then 'Italy'
            when origin_airport_code = 'SYD' then 'Australia'
            when origin_airport_code = 'WAW' then 'Poland'
            when origin_airport_code = 'YUL' then 'Canada'
            when origin_airport_code = 'YYZ' then 'Canada'
        else 'No Origin Recorded'
        end as origin_country,
        case
            when destination_airport_code = 'AKL' then 'New Zealand'
            when destination_airport_code = 'AMM' then 'Jordan'
            when destination_airport_code = 'AMS' then 'Netherlands'
            when destination_airport_code = 'ATL' then 'USA'
            when destination_airport_code = 'AUH' then 'United Arab Emirates'
            when destination_airport_code = 'AUS' then 'USA'
            when destination_airport_code = 'BAH' then 'Bahrain'
            when destination_airport_code = 'BEY' then 'Lebanon'
            when destination_airport_code = 'BFS' then 'Ireland'
            when destination_airport_code = 'BKK' then 'Thailand'
            when destination_airport_code = 'BOG' then 'Colombia'
            when destination_airport_code = 'BOM' then 'India'
            when destination_airport_code = 'BOS' then 'USA'
            when destination_airport_code = 'BRU' then 'Belgium'
            when destination_airport_code = 'BSL' then 'France'
            when destination_airport_code = 'CAI' then 'Egypt'
            when destination_airport_code = 'CDG' then 'France'
            when destination_airport_code = 'CGK' then 'Indonesia'
            when destination_airport_code = 'CNF' then 'Brazil'
            when destination_airport_code = 'CPH' then 'Denmark'
            when destination_airport_code = 'CPT' then 'South Africa'
            when destination_airport_code = 'DME' then 'Russia'
            when destination_airport_code = 'DOH' then 'Qatar'
            when destination_airport_code = 'DUS' then 'Germany'
            when destination_airport_code = 'DXB' then 'United Arab Emirates'
            when destination_airport_code = 'EWR' then 'USA'
            when destination_airport_code = 'EZE' then 'Argentina'
            when destination_airport_code = 'FCO' then 'Italy'
            when destination_airport_code = 'FRA' then 'Germany'
            when destination_airport_code = 'GIG' then 'Brazil'
            when destination_airport_code = 'GOT' then 'Sweden'
            when destination_airport_code = 'GRU' then 'Brazil'
            when destination_airport_code = 'HKG' then 'China'
            when destination_airport_code = 'HYD' then 'India'
            when destination_airport_code = 'IAD' then 'USA'
            when destination_airport_code = 'ICN' then 'South Korea'
            when destination_airport_code = 'IEV' then 'Ukraine'
            when destination_airport_code = 'IKA' then 'Iran'
            when destination_airport_code = 'ISL' then 'Turkey'
            when destination_airport_code = 'IST' then 'Turkey'
            when destination_airport_code = 'JED' then 'Saudi Arabia'
            when destination_airport_code = 'JFK' then 'New York'
            when destination_airport_code = 'JKT' then 'Indonesia'
            when destination_airport_code = 'JNB' then 'South Africa'
            when destination_airport_code = 'KBP' then 'Ukraine'
            when destination_airport_code = 'KIX' then 'Japan'
            when destination_airport_code = 'KUL' then 'Malaysia'
            when destination_airport_code = 'KWI' then 'Kuwait'
            when destination_airport_code = 'LCA' then 'Cyprus'
            when destination_airport_code = 'LHR' then 'UK'
            when destination_airport_code = 'MCT' then 'Oman'
            when destination_airport_code = 'MEL' then 'Australia'
            when destination_airport_code = 'MEX' then 'Mexico'
            when destination_airport_code = 'MHG' then 'Germany'
            when destination_airport_code = 'MNL' then 'Philippines'
            when destination_airport_code = 'MVD' then 'Uruguay'
            when destination_airport_code = 'MXP' then 'Italy'
            when destination_airport_code = 'NBO' then 'Kenya'
            when destination_airport_code = 'NRT' then 'Japan'
            when destination_airport_code = 'ORD' then 'USA'
            when destination_airport_code = 'PEK' then 'China'
            when destination_airport_code = 'PEN' then 'Malaysia'
            when destination_airport_code = 'PER' then 'Australia'
            when destination_airport_code = 'PHL' then 'USA'
            when destination_airport_code = 'PVG' then 'China'
            when destination_airport_code = 'RUH' then 'Saudi Arabia'
            when destination_airport_code = 'SCL' then 'Chile'
            when destination_airport_code = 'SEA' then 'USA'
            when destination_airport_code = 'SGN' then 'Vietnam'
            when destination_airport_code = 'SIN' then 'Singapore'
            when destination_airport_code = 'SVO' then 'Russia'
            when destination_airport_code = 'SYD' then 'Australia'
            when destination_airport_code = 'TLV' then 'Israel'
            when destination_airport_code = 'TPE' then 'Taiwan'
            when destination_airport_code = 'TUN' then 'Tunisia'
            when destination_airport_code = 'VIE' then 'Austria'
            when destination_airport_code = 'WAW' then 'Poland'
            when destination_airport_code = 'YUL' then 'Canada'
            when destination_airport_code = 'YYZ' then 'Canada'
        else 'No Destination Recorded'
        end as destination_country
    from
        renamed
)


select * from renamed_with_countries 
