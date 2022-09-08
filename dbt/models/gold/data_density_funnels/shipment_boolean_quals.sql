{{
    config(
        materialized=('table' if target.name == 'prod' else 'view'))
}}

select
  s.id shipment_id,
  any(s.has_data) has_data,
  any(s.origin_lat is not null) has_origin,
  any(s.destination_lat is not null) has_destination,
  any(s.stop_correction_attempted is true) has_stop_correction,
  any(s.goods is not null or s.goods_category_cleaned is not null) has_goods,
  any(s.conveyance_1 is not null or s.conveyance_1 != 'no conveyance recorded') has_conveyance,
  any(s.start_date_time >= '2018-01-01') has_start_time,
  any(s.end_date_time >= '2018-01-01') has_end_time
from 
  {{ref('device')}} d 
left outer join {{ref('shipment_device')}} sd on d.id = sd.device_id
left outer join {{ref('shipment')}} s on sd.shipment_id = s.id
group by 
  s.id
