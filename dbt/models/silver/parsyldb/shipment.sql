/* This table formats dates from the bronze shipment table, extracts and labels arrival months and years.
 It also filters out any shipments associated with companies that are test companies.
 */
with shipment_silver_inner as (
  select
    s.id,
    s.name,
    s.description,
    s.start,
    s.stop,
    case
      when stop is null then 'No Recorded Stop Time'
      else stop
    end stop_nulls,
    s.origin_id,
    s.destination_id,
    s.updated_at,
    s.created_at,
    s.insured_value_id,
    s.goods,
    gm.target goods_category,
    s.company_id,
    s.stopped_by_gateway == 't' stopped_by_gateway,
    s.shelf_life_lost,
    s.auto_generated == 't' auto_generated,
    s.identifiers,
    to_timestamp(start / 1000) start_date_time,
    to_timestamp(stop / 1000) end_date_time,
     extract(
      month
      from
        to_timestamp(start / 1000)
    ) departure_month,
    extract(
      year
      from
        to_timestamp(start / 1000)
    ) departure_year,
    extract(
      month
      from
        to_timestamp(stop / 1000)
    ) arrival_month,
    extract(
      year
      from
        to_timestamp(stop / 1000)
    ) arrival_year,
    o.name origin,
    d.name destination
  from
    {{ source(env_schema('bronze'), 'shipment__history') }} s
    left join {{ ref('waypoint') }} o on s.origin_id = o.id
    left join {{ ref('waypoint') }} d on s.destination_id = d.id
    left join {{ ref('shipment__goods_mapping') }} gm on s.goods = gm.source
  where
    s.__until is null
  and s.company_id not in (select id from {{ ref('test_company') }})
)
select
  *,
  {{ origin_to_country('origin') }} as origin_country,
  {{ destination_to_country('destination') }} as destination_country
from
  shipment_silver_inner

  
