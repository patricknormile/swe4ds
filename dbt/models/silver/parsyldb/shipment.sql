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
    (stop - start)/86400000 duration_days,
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
  {{ origin_to_country('origin') }} as origin_country,
  {{ destination_to_country('destination') }} as destination_country
from
  shipment_silver_inner),
conveyance as (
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
    when company_name like '%Amanda Seafood%' then 'ocean marine'
    when company_name like '%Asian Pacific%' and origin like '%China%' then 'ocean marine'
    when company_name like '%Cargill%' then 'ocean marine'
    when company_name like '%Dalian Changyu%' then 'ocean marine'
    when company_name like '%Fisher King%' then 'ocean marine'
    when company_name like '%Golden Alaska%' then 'ocean marine'
    when company_name like '%Jiangmen Zhenye%' then 'ocean marine'
    when company_name like '%PT Prima Sari%' then 'ocean marine'
    when company_name like '%PT Toba Surimi%' then 'ocean marine'
    when company_name like '%Qingdao%' then 'ocean marine'
    when company_name like '%Regal Springs%' and origin like '%Honduras' and destination like '%Medley%' then 'ocean marine'
    when company_name like '%Regal Springs%' and origin like '%Jakarta%' then 'ocean marine'
    when company_name like '%RGE Compound%' then 'ocean marine'
    when company_name like '%River City%' then 'ocean marine'
    when company_name like '%Seafood Exchange%' then 'ocean marine'
    when company_name like '%Seafresh%' then 'ocean marine'
    when company_name like '%Shantou%' then 'ocean marine'
    when company_name like '%Slade Gorton%' and origin like '%Shantou Oceanking%' then 'ocean marine'
    when company_name like '%Slade Gorton%' and origin like '%Shantou City%' then 'ocean marine'
    when company_name like '%Slade Gorton%' and origin like '%Castro%' then 'ocean marine'
    when company_name like '%Slade Gorton%' and origin like '%CHINA%' then 'ocean marine'
    when company_name like '%Slade Gorton%' and origin like '%Vietnam%' then 'ocean marine'
    when company_name like '%Slade Gorton%' and origin like '%Prima Sari%' then 'ocean marine'
    when company_name like '%Slade Gorton%' and origin like '%China%' then 'ocean marine'
    when company_name like '%Slade Gorton%' and destination like '%Lineage%' then 'ocean marine'
    when company_name like '%Stavis%' then 'ocean marine'
    when company_name like '%Vinh Hoan%' then 'ocean marine'
    when company_name like '%Western Edge%' then 'ocean marine'
    when company_name like '%Zhangzhou%' then 'ocean marine'
    when company_name like '%Het Urker%' then 'ocean marine fast boat'
    when company_name like '%Seaborn%' then 'ocean marine fast boat'
    when company_name like '%ULTCO%' and destination like '%Jessup%' then 'ocean marine fast boat'
    when company_name like '%ULTCO%' and destination like '%Boston%' then 'ocean marine fast boat'
    when company_name like '%ULTCO%' and destination like '%Los Angeles%' then 'ocean marine fast boat'
    when company_name like '%ULTCO%' and destination like '%Araho%' then 'ocean marine fast boat'
    when company_name like '%ULTCO%' and destination like '%Toronto%' then 'ocean marine fast boat'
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
  from middle),
final as (
select 
  *,
  case
  when goods is null and company_name like '%AquaChile%' then 'Fresh Seafood'
  when goods is null and company_name like '%Acme Smoked Fish%' then 'Seafood'
  when goods is null and company_name like '%Dalian Changyu%' then 'Frozen Seafood'
  when goods like '%Frozen%' and company_name like '%PT Prima Sari%' then 'Frozen Seafood'
  when goods is null and company_name like '%PT Prima Sari%' then 'Frozen Seafood'
  when goods is null and company_name like '%Samherji%' then 'Fresh Seafood'
  when goods is null and company_name like '%Cozy Harbor%' then 'Seafood'
  when goods is null and company_name like '%Tri Marine%' then 'Frozen Seafood'
  when goods is null and company_name like '%Seafresh%' then 'Frozen Seafood'
  when goods is null and company_name like '%Western Edge Seafood%' then 'Frozen Seafood'
  when goods is null and company_name like '%RGE Compound%' then 'Seafood'
  when goods is null and company_name like '%Stavis%' then 'Seafood'
  when company_name like '%Vinh Hoan%' then 'Frozen Seafood'
  when company_name like '%Zhangzhou%' then 'Frozen Seafood'
  when goods like '%REFRIGERATED SEAFOOD%' then 'Seafood'
  when goods like '%FROZEN RAW & COOKED PEELED, RAW SHRIMP SKEWERS AND SUSHI%' then 'Frozen Seafood'
  when goods like '%FROZEN RAW PEELED%' then 'Frozen Seafood'
  when goods like '%FROZEN RAW & COOKED PEELED%' then 'Frozen Seafood'
  else goods_category
  end goods_category_cleaned
from 
  conveyance)
select distinct * from final

