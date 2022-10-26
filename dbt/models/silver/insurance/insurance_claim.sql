with source as (

    select * from {{ source('google_sheets', 'insurance_claim_record') }}

),

renamed as (

    select
        _row as id,
        policy_number,
        (deductible * 100)::int as deductible,
        (fees * 100)::int as fees,
        (net_claim_reserve * 100)::int as net_claim_reserve,
        loss_location,
        surveyor_tpa_ref,
        transit_or_storage,
        commodity,
        cause,
        lawyer,
        client,
        surveyor_tpa,
        case conveyance
            when 'null' then null
            else conveyance
        end as conveyance,
        insured_contact,
        case
            when regexp_like(date_of_loss, '\\d{1,2}/\\d{1,2}/\\d{4}') then to_date(date_of_loss, 'M/d/yyyy')
        end as date_of_loss,
        case
            when regexp_like(policy_period, '\\d{1,2}/\\d{1,2}/\\d{4}\\s*-\\s*\\d{1,2}/\\d{1,2}/\\d{4}') then to_date(regexp_extract(policy_period, '(\\d{1,2}/\\d{1,2}/\\d{4})\\s*-\\s*(\\d{1,2}/\\d{1,2}/\\d{4})', 1), 'M/d/yyyy')
        end as policy_start,
        case
            when regexp_like(policy_period, '\\d{1,2}/\\d{1,2}/\\d{4}\\s*-\\s*\\d{1,2}/\\d{1,2}/\\d{4}') then to_date(regexp_extract(policy_period, '(\\d{1,2}/\\d{1,2}/\\d{4})\\s*-\\s*(\\d{1,2}/\\d{1,2}/\\d{4})', 2), 'M/d/yyyy')
        end as policy_end,
        case
            when regexp_like(date_of_fnol, '\\d{1,2}/\\d{1,2}/\\d{4}') then to_date(date_of_fnol, 'M/d/yyyy')
        end as date_of_fnol,
        container_number,
        parsyl_insurance_claim_reference,
        insurer_binder_facility

    from source

)

select * from renamed

