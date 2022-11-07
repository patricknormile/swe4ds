with renamed as (
  select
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
), filtered as (
  select
    *
  from renamed
  where
    severity is not null
    and exc_start_date_time >= '2018-01-01'
    and exc_stop_date_time > exc_start_date_time
)

select * from filtered
