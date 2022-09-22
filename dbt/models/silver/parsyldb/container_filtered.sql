{{
    config(
        materialized=('table' if target.name == 'prod' else 'view')
    )
}}

select
    {{dbt_utils.star(from=source('prod_bronze', 'container__history'), except=["__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'container__history') }}
where
    __until is null
    and company_id in (select id from {{ref('company')}} as c)




