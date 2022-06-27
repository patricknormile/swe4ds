{# /* Removing rows where severity is null as they 
make up 0.03% of the total temperature excursion table, 
and there isn't a good business reason as to why severity
should be null on those rows.  */ #}
with temp_exc as (select
    id exc_id,
    device_id device_id,
    to_timestamp(start/1000) exc_start_date_time,
    to_timestamp(stop/1000) exc_stop_date_time,
    degree_minutes,
    polarity,
    severity,
    (stop - start)/60000 elapsed_exc_min,
    (stop - start)/ 86400000 elapsed_exc_days
from
    {{ source('prod_bronze', 'temperature_excursion__history') }}
where
    __until is null
and severity is not null)

select * from temp_exc
