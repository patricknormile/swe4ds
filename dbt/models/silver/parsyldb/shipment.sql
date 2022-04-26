/* This table formats dates from the bronze shipment table, extracts and labels arrival months and years.
 It also filters out any shipments associated with companies that are test companies.
 */
with shipment_silver_inner as (
  select
    c.name company_name,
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
    left join {{ ref('company') }} c  on s.company_id = c.id
    left join {{ ref('waypoint') }} o on s.origin_id = o.id
    left join {{ ref('waypoint') }} d on s.destination_id = d.id
    left join {{ ref('shipment__goods_mapping') }} gm on s.goods = gm.source
  where
    s.__until is null
  and s.company_id not in (select id from {{ ref('test_company') }})
),
middle as (
select
  *,
  end_date_time - start_date_time shipment_duration,
  {{ origin_to_country('origin') }} as origin_country,
  {{ destination_to_country('destination') }} as destination_country
from
  shipment_silver_inner)

select
  *,
  case
    when company_name like '%Arnarlax%' then 'air'
    when company_name like '%ksson sf%' then 'air'
    when company_name like '%Hudson Structured%' then 'air'
    when company_name like '%IcelandAir%' then 'air'
    when company_name like '%Niceland%' then 'air'
    when company_name like '%PFSCM%' then 'air'
    when company_name like '%Regal Springs%' and origin like '%Honduras%' and destination like '%Jessup%' then 'air'
    when company_name like '%Samherji%' then 'air'
    when company_name like '%Slade%' and origin like '%Iceland%' and destination like '%Boston%' then 'air'
    when company_name like '%Slade%' and origin like '%Hafnarfjordur%' and destination like '%Boston%' then 'air'
    when company_name like '%ULTCO%' and origin like '%Iceland%' and destination like '%KEF%' then 'air'
    when company_name like '%Amanda Seafood%' then 'marine'
    when company_name like '%Asian Pacific%' and origin like '%China%' then 'marine'
    when company_name like '%Cargill%' then 'marine'
    when company_name like '%Dalian Changyu%' then 'marine'
    when company_name like '%Fisher King%' then 'marine'
    when company_name like '%Golden Alaska%' then 'marine'
    when company_name like '%Jiangmen Zhenye%' then 'marine'
    when company_name like '%PT Prima Sari%' then 'marine'
    when company_name like '%PT Toba Surimi%' then 'marine'
    when company_name like '%Qingdao%' then 'marine'
    when company_name like '%Regal Springs%' and origin like '%Honduras' and destination like '%Medley%' then 'marine'
    when company_name like '%Regal Springs%' and origin like '%Jakarta%' then 'marine'
    when company_name like '%RGE Compound%' then 'marine'
    when company_name like '%River City%' then 'marine'
    when company_name like '%Seafood Exchange%' then 'marine'
    when company_name like '%Seafresh%' then 'marine'
    when company_name like '%Shantou%' then 'marine'
    when company_name like '%Slade Gorton%' and origin like '%Shantou Oceanking%' then 'marine'
    when company_name like '%Slade Gorton%' and origin like '%Shantou City%' then 'marine'
    when company_name like '%Slade Gorton%' and origin like '%Castro%' then 'marine'
    when company_name like '%Slade Gorton%' and origin like '%CHINA%' then 'marine'
    when company_name like '%Slade Gorton%' and origin like '%Vietnam%' then 'marine'
    when company_name like '%Slade Gorton%' and origin like '%Prima Sari%' then 'marine'
    when company_name like '%Slade Gorton%' and origin like '%China%' then 'marine'
    when company_name like '%Slade Gorton%' and destination like '%Lineage%' then 'marine'
    when company_name like '%Stavis%' then 'marine'
    when company_name like '%Vinh Hoan%' then 'marine'
    when company_name like '%Western Edge%' then 'marine'
    when company_name like '%Zhangzhou%' then 'marine'
    when company_name like '%Het Urker%' then 'marine fast boat'
    when company_name like '%Seaborn%' then 'marine fast boat'
    when company_name like '%ULTCO%' and destination like '%Jessup%' then 'marine fast boat'
    when company_name like '%ULTCO%' and destination like '%Boston%' then 'marine fast boat'
    when company_name like '%ULTCO%' and destination like '%Los Angeles%' then 'marine fast boat'
    when company_name like '%ULTCO%' and destination like '%Araho%' then 'marine fast boat'
    when company_name like '%ULTCO%' and destination like '%Toronto%' then 'marine fast boat'
    when company_name like '%Acme Smoked Fish%'  then 'truck'
    when company_name like '%Asian Pacific%' and origin like '%Lineage%' and destination like '%Araho%' then 'truck'
    when company_name like '%Blue Harvest%' then 'truck'
    when company_name like '%Go Green%' then 'truck'
    when company_name like '%KEHE%' then 'truck'
    when company_name like '%Pacific Sustainable Seafood%'  then 'truck'
    when company_name like '%Restaurant Depot%'  then 'truck'
    when company_name like '%Vita%'  then 'truck'
    when company_name like '%Wellfleet Shellfish%' then 'truck'
    when company_name like '%Regal Springs%' and origin like '%Mexico%' and destination like '%Los Angeles%'  then 'truck'
    when company_name like '%Regal Springs%' and origin like '%Mexico%' and destination like '%Laredo%'  then 'truck'
    else 'no conveyance recorded'
    end conveyance_1,
    case
    when company_name like '%Hudson%' then 'truck'
    when company_name like '%IcelandAir Cargo%' and origin like '%Iceland%' and destination like '%US Foods%' then 'truck'
    when company_name like '%IcelandAir%' and origin like '%KEF%' and destination like '%Boston%' then 'truck'
    when company_name like '%Niceland%' and destination like '%CFI BOS%' then 'truck'
    when company_name like '%Niceland%' and destination like '%Los Angeles%' then 'truck'
    when company_name like '%Niceland%' and destination like '%DEN%' then 'truck'
    when company_name like '%Niceland%' and destination like '%CFI LAX%' then 'truck'
    when company_name like '%Niceland%' and destination like '%CFI SFO%' then 'truck'
    when company_name like '%PFSCM%' then 'truck'
    when company_name like '%Regal Springs%' then 'truck'
    when company_name like '%Samherji%' then 'truck'
    when company_name like '%Slade Gorton%' then 'truck'
    when company_name like '%ULTCO%' then 'truck'
    when company_name like '%Amanda Seafood%' then 'truck'
    when company_name like '%Asian Pacific%' then 'truck'
    when company_name like '%Golden Alaska%' then 'truck'
    when company_name like '%Jiangmen Zhenye%' then 'truck'
    when company_name like '%PT Prima Sari%' then 'truck'
    when company_name like '%PT Toba Surimi%' then 'truck'
    when company_name like '%Qingdao%' then 'truck'
    when company_name like '%RGE Compound%' then 'truck'
    when company_name like '%River City Seafood%' then 'truck'
    when company_name like '%Seafood Exchange%' then 'truck'
    when company_name like '%Seafresh%' then 'truck'
    when company_name like '%Shantou Oceanking%' then 'truck'
    when company_name like '%Stavis Seafoods%' then 'truck'
    when company_name like '%Vinh Hoan Corporation%' then 'truck'
    when company_name like '%Western Edge%' then 'truck'
    when company_name like '%Zhangzhou Wantong%' then 'truck'
    when company_name like '%Seaborn%' then 'truck'
    when company_name like '%ULTCO%' then 'truck'
    else 'no conveyance recorded'
  end conveyance_2
  from middle

