/* this table pulls all relevant light excursion info from the light_excursion_silver table and joins it with 
shipment_silver and company_silver in order to grab shipment & company context data around light excursions only. 

This model also filters excursions using the following logic: 
    * All light excursions must begin at least one hour after the shipment start time.
    * All light excursions must end after the shipment start time--this eliminates bogus excursions happening when a device is turned on/a shipment is started before the device is placed with the goods.
    * All light excursions must end less than one month after the shipment's end date--this allows for late data upload post shipment.
    */
select
    c.name company_name,
    c.id company_id,
    le.light_exc_id,
    le.device_id,
    le.exc_start_date_time,
    le.exc_stop_date_time,
    le.lumens,
    le.elapsed_exc_min,
    le.elapsed_exc_days,
    s.id shipment_id,
    s.start_date_time ship_start_date_time,
    s.end_date_time ship_end_date_time,
    s.goods
from
    {{ ref('shipment') }} s
    join {{ ref('shipment_device')}} sd on s.id = sd.shipment_id
    join {{ ref('company')}} c on s.company_id = c.id
    left join {{ ref('light_excursion')}} le on sd.device_id = le.device_id
where
    le.exc_stop_date_time > s.start_date_time
and 
    le.exc_stop_date_time <= s.end_date_time + '720 hour' :: interval
    