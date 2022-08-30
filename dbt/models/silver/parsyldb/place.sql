/* Renamed 'place' instead of 'group' to increase ease of use. */
select
    {{dbt_utils.star(from=source('prod_bronze', 'group__history'), except=["properties", "__as_of", "__until"])}},
    properties:type::string type,
    properties:storage::boolean,
    properties:shippingOrigin::boolean,
    properties:shippingDestination::boolean
from
    {{ source('prod_bronze', 'group__history') }}
where
    __until is null
