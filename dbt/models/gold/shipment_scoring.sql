/* Routes that have any number of alarms then get assigned 'red', 
routes with warnings but no alarms get assigned 'yellow', and routes with no temp abuse are green.
During review, ask Andrew about data delay for restaurant depot and others.  */

/*
Need to retrieve all device ids,
shipment ids, and shipment arrival dates
where devices have data within the shipment
date range. 

then grab te_formatted data with device ids,
excursion severities, excursion start dates. 

then join those tables on device id, with 
a where clause that populates excursion
information for excursion dates that 
are in between the shipment start and end date. 


*/
--format dates
with shipment_dates_formatted as (
  select
    id shipment_id,
    arrived_at :: date arrival_date,
    departed_at :: date departure_date
  from
    {{ref('shipment')}}
),
non_null_temps as (
  select
    s.shipment_id,
    dsd.device_id,
    dsd.data_offload,
    --double checks to make sure there was at least one offload in the shipment date range.
    s.arrival_date,
    s.departure_date
  from
    {{ref('data_status_device_date')}} dsd
    join {{ref('shipment_device')}} sd on dsd.device_id = sd.device_id
    join shipment_dates_formatted s on sd.shipment_id = s.shipment_id
  where
    dsd.temperature is not null
    and dsd.`date` between s.departure_date
    and s.arrival_date
),
te_formatted as (
  select
    device_id,
    exc_id,
    exc_start_date_time :: date exc_start_date,
    severity
  from
    {{ref('temperature_excursion')}}
),
devices_excursions as (
  select
    n.shipment_id,
    n.arrival_date,
    max(te.severity) main_severity
  from
    non_null_temps n
    left join te_formatted te on n.device_id = te.device_id
  where
    te.exc_start_date between n.departure_date
    and n.arrival_date
  group by
    n.shipment_id,
    n.arrival_date
)

/*Looker gets mad at nulls so handling them here.*/

select
    shipment_id,
    arrival_date,
    case
        when main_severity is null then 1
        when main_severity = 0 or main_severity = 1 then 2
        when main_severity = 2 then 3
    end main_severity 
from
    devices_excursions


/*This table should then get joined with the normal shipments table to score routes in the same way. */
