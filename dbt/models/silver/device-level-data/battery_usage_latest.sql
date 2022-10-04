select
  device_id,
  max(battery_used) as battery_used
from
    {{ ref('battery_usage') }}
group by
    device_id
