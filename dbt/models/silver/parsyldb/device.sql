select
    {{dbt_utils.star(
        from=source('prod_bronze', 'device__history'),
        relation_alias="d",
        except=["id", "device_id", "nice_id", "group_id", "__as_of", "__until"]
    )}},
    d.device_id as id,
    d.id as device_id_long,
    d.device_id as device_id_med,
    d.nice_id as device_id_short,
    d.group_id as place_id,
    b.batch,
    b.hardware_revision,
    b.description,
    b.manufacturer,
    b.version,
    case b.model when '' then 'Trek Unknown' else b.model end as model,
    b.make,
    b.type,
    df.set_at_fulfillment place_set_at_fulfillment,
    df.arrived_at fulfillment_arrived_at
from
    {{ source('prod_bronze', 'device__history') }} as d
    join {{ ref('device_batch')}} b on d.batch_id = b.id
    left join {{ ref('device_facility_latest')}} df on d.device_id = df.device_id
where
    d.__until is null

