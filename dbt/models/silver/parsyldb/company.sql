{{
    config(
        materialized=('incremental' if target.name == 'prod' else 'view'),
        unique_key='id'
    )
}}

select
    {{dbt_utils.star(from=source('prod_bronze', 'company__history'), except=["settings", "__as_of", "__until"])}},
    coalesce((settings : market)::string, 'Cold Chain') AS market,
    (settings : isInsured)::boolean AS is_insured,
    (settings : canDownloadCsv)::boolean AS can_download_csv,
    (settings : shippingExperience)::string AS shipping_experience
from
    {{ source('prod_bronze', 'company__history') }}
where
    __until is null
    and (settings : isTest)::boolean is not true
    {%- if is_incremental() %}
    and updated_at > (SELECT max(updated_at) FROM {{ this }})
    {%- endif %}
