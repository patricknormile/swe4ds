select
  s.id shipment_id,
  any(s.has_data) has_data,
  any(s.origin_lat is not null) has_origin,
  any(s.destination_lat is not null) has_destination,
  any(s.stop_correction_attempted is true) has_stop_correction,
  any(s.commodity_check is true) has_commodity_or_profile,
  any(s.conveyance_1 is not null) has_conveyance,
  any(s.start_date_time >= '2018-01-01') has_start_time,
  case when any(s.end_date_time >= '2018-01-01') then true else false end has_end_time
from
  {{ref('device')}} d
left outer join {{ref('shipment_device')}} sd on d.id = sd.device_id
left outer join {{ref('shipment')}} s on sd.shipment_id = s.id
group by
  s.id
