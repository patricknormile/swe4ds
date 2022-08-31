/* Renamed 'place' instead of 'group' to increase ease of use. */
select
    {{dbt_utils.star(from=source('prod_bronze', 'group__history'), except=["properties", "deleted_at", "__as_of", "__until"])}},
    properties:type::string type,
    properties:storage::boolean,
    properties:shippingOrigin::boolean as shipping_origin,
    properties:shippingDestination::boolean as shipping_destination
from
    {{ source('prod_bronze', 'group__history') }}
where
    __until is null
    and deleted_at is null
    and properties:type::string is not null
    and properties:type::string not in ('testgroupypedepth0')
