{{
    config(
        materialized=('table' if target.name == 'prod' else 'view')
    )
}}

with all_flags as (
select
  s.id shipment_id,
  any(s.has_data) has_data,
  any(s.origin_lat is not null) has_origin,
  any(s.destination_lat is not null) has_destination,
  any(s.stop_correction_attempted is true) has_stop_correction,
  any(s.goods is not null or s.goods_category_cleaned != 'Unknown') has_goods,
  any(s.conveyance_1 is not null or s.conveyance_1 != 'no conveyance recorded') has_conveyance,
  any(s.start_date_time >= '2018-01-01') has_start_time,
  any(s.end_date_time >= '2018-01-01') has_end_time
from 
  {{ref('device')}} d 
left outer join {{ref('shipment_device')}} sd on d.id = sd.device_id
left outer join {{ref('shipment')}} s on sd.shipment_id = s.id
group by 
  s.id
),
fully_qualified as (
  select
    'fully_qualified' as qual_level,
    count(shipment_id) as shipment_count
  from
    all_flags
  where
    has_data and 
    has_origin and 
    has_destination and 
    has_stop_correction and 
    has_goods and 
    has_conveyance and
    has_start_time and 
    has_end_time
),
all_minus_stop_correction as (
  select
    'all_minus_stop_correction' as qual_level,
    count(shipment_id) as shipment_count
  from
    all_flags
  where
    has_data is true and 
    has_origin is true  and 
    has_destination is true  and 
    has_stop_correction is false and 
    has_goods is true and 
    has_conveyance is true and
    has_start_time is true and 
    has_end_time is true
),
all_minus_origin as (
  select
    'all_minus_origin' as qual_level,
    count(shipment_id) as shipment_count
  from
    all_flags
  where
    has_data is true and 
    has_origin is false  and 
    has_destination is true  and 
    has_stop_correction is true and 
    has_goods is true and 
    has_conveyance is true and 
    has_start_time is true and 
    has_end_time is true
),
all_minus_destination as (
  select
    'all_minus_destination' as qual_level,
    count(shipment_id) as shipment_count
  from
    all_flags
  where
    has_data is true and 
    has_origin is true  and 
    has_destination is false  and 
    has_stop_correction is true and 
    has_goods is true and 
    has_conveyance is true and
    has_start_time is true and 
    has_end_time is true
),
all_minus_goods as (
  select
    'all_minus_goods' as qual_level,
    count(shipment_id) as shipment_count
  from
    all_flags
  where
    has_data is true and 
    has_origin is true  and 
    has_destination is true  and 
    has_stop_correction is true and 
    has_goods is false and 
    has_conveyance is true and
    has_start_time is true and 
    has_end_time is true
),
all_minus_temperature as (
  select
    'all_minus_temperature' as qual_level,
    count(shipment_id) as shipment_count
  from
    all_flags
  where
    has_data is false and 
    has_origin is true  and 
    has_destination is true  and 
    has_stop_correction is true and 
    has_goods is true and 
    has_conveyance is true and
    has_start_time is true and 
    has_end_time is true
),
all_minus_conveyance as (
  select
    'all_minus_conveyance' as qual_level,
    count(shipment_id) as shipment_count
  from
    all_flags
  where
    has_data is true and 
    has_origin is true  and 
    has_destination is true  and 
    has_stop_correction is true and 
    has_goods is true and 
    has_conveyance is false and
    has_start_time is true and 
    has_end_time is true
),
all_minus_start as (
  select
    'all_minus_conveyance' as qual_level,
    count(shipment_id) as shipment_count
  from
    all_flags
  where
    has_data is true and 
    has_origin is true  and 
    has_destination is true  and 
    has_stop_correction is true and 
    has_goods is true and 
    has_conveyance is true and
    has_start_time is false and 
    has_end_time is true
),
all_minus_end as (
  select
    'all_minus_conveyance' as qual_level,
    count(shipment_id) as shipment_count
  from
    all_flags
  where
    has_data is true and 
    has_origin is true  and 
    has_destination is true  and 
    has_stop_correction is true and 
    has_goods is true and 
    has_conveyance is true and
    has_start_time is true and 
    has_end_time is false
),
raw_shipment_count as (
  select
    'raw_shipment_count' as qual_level,
    count(id) as shipment_count
  from
    {{ref('shipment')}}
)


select
  *
from
  fully_qualified
union
select
  *
from
  all_minus_stop_correction
union
select
  *
from
  all_minus_origin
union
select
  *
from
  all_minus_destination
union
select
  *
from
  all_minus_goods
union
select
  *
from
  all_minus_temperature
union
select
  *
from
  all_minus_conveyance
union
select
  *
from
  all_minus_start
union
select
  *
from
  all_minus_end
union
select
  *
from
  raw_shipment_count
