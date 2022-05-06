/* This model is identical to shipment_silver, except for it only captures shipments that have a null stop time. */

with shipment_silver_inner as (
     select
          * except(status),
          to_timestamp(start/1000)::date start_date,
          to_timestamp(start/1000) start_date_time,
          to_timestamp(stop/1000)::date end_date,
          to_timestamp(stop/1000) end_date_time,
          extract(month from to_timestamp(start/1000)) departure_month,
          extract(year from to_timestamp(start/1000)) departure_year
     from
          {{ source(env_schema('bronze'), 'shipment__history') }}
     where
          __until is null
          and stop is null
          and company_id not in (select id from {{ source(env_schema('bronze'), 'test_company_id') }}))
select
  *, {{ month_name('departure_month') }} as departure_month_name
from shipment_silver_inner
