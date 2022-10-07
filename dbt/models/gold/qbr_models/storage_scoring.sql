{# /* Goal: Output a list of device ids, associated container ids, record dates, excursion dates where applicable,
and excursion severities. Then, use this list to determine for any given date that a device was recording temp data for a storage asset
whether there was an alarm, warning, or no excursion.

In the event that a device records multiple excursions on one day, take only the value of the worst
excursion (max(severity)) and store it in this table. */


/* First, retrieve all non-null temp data for container devices
as well as their associated container ids. */ #}

with non_null_temps as (
  select
    dsd.device_id,
    dc.container_id,
    dsd.date recorded_date,
    dsd.temperature
  from
    {{ref('data_status_device_date')}} dsd
    join {{ref('device_container')}} dc on dsd.device_id = dc.device_id
  where
    dsd.temperature is not null
    and dsd.date >= dc.associated_at
    and (dc.disassociated_at is null or dsd.date <= dc.disassociated_at)
),
/* Then, join the first CTE & temp excursion table
device id and date, because for any given date we need to be able to know whether
or not there was an excursion on that specific date. */

devices_excursions as (
select
  n.container_id,
  n.device_id,
  n.recorded_date,
  te.exc_start_date_time :: date exc_start_date,
  te.severity
from
  non_null_temps n
  left join {{ref('temperature_excursion')}} te on n.device_id = te.device_id
  and te.exc_start_date_time :: date = n.recorded_date :: date)

 /*Finally, group all the devices_excursions data by date
 so that we only have one severity for each date. We only
 want to know whether or not there was an alarm, warning, or
 excursion (or nothing) on a given date, not the count right now. */
select
    container_id,
    device_id,
    recorded_date,
    exc_start_date,
    case coalesce(max(severity), -1)
      when -1 then 1
      when 0 then 2
      when 1 then 2
      when 2 then 3
    end main_severity
from
    devices_excursions
group by
    exc_start_date,
    recorded_date,
    device_id,
    container_id

