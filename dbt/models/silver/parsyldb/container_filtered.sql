select
    {{dbt_utils.star(from=source('prod_bronze', 'container__history'), except=["__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'container__history') }}
where
    __until is null
    and company_id not in (select id from {{ source('prod_bronze', 'test_company_id') }})




