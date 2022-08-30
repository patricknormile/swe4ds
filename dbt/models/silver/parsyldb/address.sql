select
    {{dbt_utils.star(from=source('prod_bronze', 'address__history'), relation_alias="a", except=[ "__as_of", "__until"])}}
from
    {{ source('prod_bronze', 'address__history') }} AS a
where
    __until is null