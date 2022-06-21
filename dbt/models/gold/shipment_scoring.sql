/* Routes that have any number of alarms then get assigned 'red', 
routes with warnings but no alarms get assigned 'yellow', and routes with no temp abuse are green.
During review, ask Andrew about data delay for restaurant depot and others.  */

/*Grab shipment IDs, all associated device ids, and severities. Make sure it's only shipmetns w/available data,
hence pulling from 'shipment_data_status_company_info'*/

with shipments_excursions as (
    select
        s.id shipment_id,
        te.device_id,
        te.exc_id,
        te.severity
    from
        {{ref('shipment_device')}} sd
    left join 
        {{ref('shipment')}} s on sd.shipment_id = s.id
    left join --left join so devices without any excursions are included. 
        {{ref('temp_excursion_insurance')}} te on sd.device_id = te.device_id
    where s.origin is not null and s.destination is not null ),

    /*Count number of excursions in each severity level, return one row per severity per shipment*/

exc_counts as (
    select
        shipment_id,
        severity,
        count(distinct exc_id) exc_count
    from
        shipments_excursions
    group by
        shipment_id,
        severity
    order by
        shipment_id, severity),

/*Select & return the maximum severity per shipment. 
If a shipment has had ANY alarms, it will be scored 'red'. 
If it has had ANY warnings or excursions, but NO alarms, it will be scored 'yellow'. 
If it has had NO TEMPERATURE ABUSE, it will be scored 'green.' */

grouped_shipments as (
    select
        shipment_id,
        max(severity) main_severity
    from
        exc_counts
    group by
        shipment_id
    order by main_severity)

/*Looker gets mad at nulls so handling them here.*/

select
    shipment_id,
    case
        when main_severity is null then 1
        when main_severity = 0 or main_severity = 1 then 2
        when main_severity = 2 then 3
    end main_severity 
from
    grouped_shipments


/*This table should then get joined with the normal shipments table to score routes in the same way. */
