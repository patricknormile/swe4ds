select
    * except(settings, __as_of, __until),
    settings:isInsured::boolean is_insured,
    settings:canDownloadCsv::boolean can_download_csv,
    settings:shippingExperience::string shipping_experience
from
    {{ source(env_schema('bronze'), 'company__history') }}
where
    __until is null
    and id not in (select id from {{ ref('test_company') }})
