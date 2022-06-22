select
    {{dbt_utils.star(from=source('prod_bronze', 'company__history'), relation_alias="c", except=["settings", "__as_of", "__until"])}},
    i.name AS industry,
    (c.settings : isInsured)::boolean AS is_insured,
    (c.settings : canDownloadCsv)::boolean AS can_download_csv,
    (c.settings : shippingExperience)::string AS shipping_experience
from
    {{ source('prod_bronze', 'company__history') }} AS c
    left outer join {{ source('prod_bronze', 'company_industry') }} AS ci ON c.id = ci.company_id
    left outer join {{ source('prod_bronze', 'industry') }} AS i ON ci.industry_id = i.id
where
    __until is null
    and c.id not in (select id from {{ source('prod_bronze', 'test_company_id') }})
