/*
this table pulls all relevant temp excursion (for shipments) info from the temperature_excursion silver table and 
joins it with shipment_silver and company_silver in order to grab shipment & company context data
around temp excursions only. 

This model also filters excursions using the following logic: 
    * All temp excursions must begin at least one hour after the shipment start time.
    * All temp excursions must end after the shipment start time--this eliminates bogus excursions happening when a device is turned on/a shipment is started before the device is placed with the goods.
    * All temp excursions must end less than one month after the shipment's end date--this allows for late data upload post shipment.
    */
select
    c.name company_name,
    c.id company_id,
    te.exc_id,
    te.device_id,
    te.severity,
    te.polarity,
    case when te.polarity = true then 'above_spec' when te.polarity = false then 'below_spec' else 'error' end exc_type,
    te.exc_start_date_time,
    te.exc_stop_date_time,
    te.degree_minutes,
    te.elapsed_exc_min,
    te.elapsed_exc_days,
    s.id shipment_id,
    s.start_date_time ship_start_date_time,
    s.end_date_time ship_end_date_time,
    s.goods,
    s.goods_category_cleaned,
    s.origin,
    s.destination,
    s.origin_country,
    s.destination_country
from
    {{ ref('shipment') }} s
    join {{ ref('shipment_device')}} sd on s.id = sd.shipment_id
    join {{ ref('company')}} c on s.company_id = c.id
    left join {{ ref('temperature_excursion')}} te on sd.device_id = te.device_id

