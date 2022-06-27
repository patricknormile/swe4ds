with shipment_segmented as (
  select
    id shipment_id,
    departed_at,
    arrived_at,
    departed_at + duration.one_third as first_third_stop_time,
    departed_at + 2 * duration.one_third as second_third_stop_time
  from
    {{ ref('shipment') }}
    inner join lateral (
        select
            ((arrived_at - departed_at)::interval minute) / 3 as one_third
    ) as duration
)
select
  s.shipment_id,
  te.device_id,
  te.severity,
  te.exc_start_date_time,
  case
    when te.exc_start_date_time between s.departed_at and s.first_third_stop_time then 'first third'
    when te.exc_start_date_time between s.first_third_stop_time and s.second_third_stop_time then 'second third'
    when te.exc_start_date_time between s.second_third_stop_time and s.arrived_at then 'third third'
    else 'error'
  end excursion_timing
from
  {{ ref('temp_excursion_insurance') }} te
  left join {{ ref('shipment_device') }} sd on te.device_id = sd.device_id
  left join shipment_segmented s on sd.shipment_id = s.shipment_id
