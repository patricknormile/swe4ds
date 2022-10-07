/*
this table pulls all relevant temp excursion (for storage) info from the temperature_excursion silver table and joins it with shipment_silver
and company_silver in order to grab shipment & company context data around temp excursions only.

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
    te.exc_start_date_time,
    te.exc_stop_date_time,
    te.degree_minutes,
    te.elapsed_exc_min,
    te.elapsed_exc_days,
    cnt.id container_id,
    cnt.created_at
from
    {{ ref('container') }} cnt
    join {{ ref('device_container') }} dc on dc.container_id = cnt.id
    join {{ ref('company') }} c on cnt.company_id = c.id
    left join {{ ref('temperature_excursion') }} te on dc.device_id = te.device_id
where
    -- This filter is an approximation and is not accurate in the case that a device was
    -- reassigned to another container while an excursion was underway.
    te.exc_start_date_time >= dc.associated_at
    and (dc.disassociated_at is null or te.exc_start_date_time <= dc.disassociated_at)
