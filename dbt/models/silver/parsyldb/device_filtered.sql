select
    {{dbt_utils.star(
        from=source('prod_bronze', 'device__history'),
        except=["id", "device_id", "nice_id", "__as_of", "__until"]
    )}},
    device_id as id,
    id as device_id_long,
    device_id as device_id_med,
    nice_id as device_id_short
from
    {{ source('prod_bronze', 'device__history') }}
where
    __until is null

