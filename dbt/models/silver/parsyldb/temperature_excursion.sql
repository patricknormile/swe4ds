with renamed as (
  select
    id exc_id,
    device_id device_id,
    case
      when `start` > 0 then to_timestamp(`start`/1000)
    end as exc_start_date_time,
    case
      when `stop` > 0 then to_timestamp(`stop`/1000)
    end as exc_stop_date_time,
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
    and (
      exc_stop_date_time > exc_start_date_time
      or exc_stop_date_time is null
    )
)

select * from filtered
