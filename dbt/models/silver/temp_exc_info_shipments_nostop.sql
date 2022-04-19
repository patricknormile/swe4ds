/* this table pulls all relevant temp excursion (for shipments with no stop time) info from the temperature_excursion silver table 
and joins it with shipment_silver and company_silver in order to grab shipment & company context data around temp excursions only & for shipments with no stop time. 

This model also filters excursions using the following logic: 
    * All temp excursions must begin at least one hour after the shipment start time.
    * All temp excursions must end after the shipment start time--this eliminates bogus excursions 
    happening when a device is turned on/a shipment is started before the device is placed with the goods.
    */
select
    c.name company_name,
    c.id company_id,
    te.exc_id,
    te.device_id,
    te.severity,
    te.exc_start_date_time,
    te.exc_stop_date_time,
    te.degree_minutes,
    te.elapsed_exc_min,
    te.elapsed_exc_days,
    s.id shipment_id,
    s.start_date_time ship_start_date_time,
    s.end_date_time ship_end_date_time,
    s.goods
from
    {{ ref('shipments_no_stop') }} s
    join {{ ref('shipment_device')}} sd on s.id = sd.shipment_id
    join {{ ref('company')}} c on s.company_id = c.id
    left join {{ ref('temperature_excursion')}} te on sd.device_id = te.device_id
where
    te.exc_start_date_time > s.start_date_time
and
    te.exc_stop_date_time > s.start_date_time
and 
    te.exc_start_date_time >= s.start_date_time + '1 hour' :: interval 
    