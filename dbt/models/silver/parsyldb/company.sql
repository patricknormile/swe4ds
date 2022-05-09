select
    c.* except(settings, __as_of, __until),
    i.name AS industry,
    (c.settings : isInsured)::boolean AS is_insured,
    (c.settings : canDownloadCsv)::boolean AS can_download_csv,
    (c.settings : shippingExperience)::string AS shipping_experience
from
    {{ source(env_schema('bronze'), 'company__history') }} AS c
    left outer join {{ source(env_schema('bronze'), 'company_industry') }} AS ci ON c.id = ci.company_id
    left outer join {{ source(env_schema('bronze'), 'industry') }} AS i ON ci.industry_id = i.id
where
    __until is null
    and c.id not in (select id from {{ source(env_schema('bronze'), 'test_company_id') }})
