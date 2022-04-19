/* This table provides enrichments/small adjustments to light excursion table. */
with le_inner as (
    select
        id light_exc_id,
        device_id device_id,
        to_timestamp(start/1000) exc_start_date_time,
        to_timestamp(stop/1000) exc_stop_date_time,
        (stop - start)/60000 elapsed_exc_min,
        (stop - start)/ 86400000 elapsed_exc_days,
        threshold,
        polarity,
        lumens
    from
        {{ source(env_schema('bronze'), 'light_excursion__history') }}
    where
        __until is null
        and stop > start
)
select
  *
from le_inner 
