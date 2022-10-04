select
    {{dbt_utils.star(
        from=ref('device_filtered'),
        relation_alias="d",
        except=["group_id"]
    )}},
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
    df.arrived_at fulfillment_arrived_at,
    bul.battery_used,
    case
        when b.battery_capacity is not null and b.battery_capacity > 0 then
            least(1.0, bul.battery_used / b.battery_capacity) * 100
    end as battery_approx_pct_used
from
    {{ ref('device_filtered') }} as d
    inner join {{ ref('device_batch')}} b on d.batch_id = b.id
    left outer join {{ ref('device_facility_latest')}} df on d.id = df.device_id
    left outer join {{ ref('battery_usage_latest') }} as bul on d.id = bul.device_id
