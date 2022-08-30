
{{
    config(
        materialized=('incremental' if target.name == 'prod' else 'view'),
        unique_key='id'
    )
}}
with shipment_current as (
  select
    {{dbt_utils.star(from=source('prod_bronze', 'shipment__history'), except=["__as_of", "__until"])}}
  from
    {{ source('prod_bronze', 'shipment__history') }}
  where
  
    __until is null
),
with_corrected_stop as (
  select
    {{dbt_utils.star(from=source('prod_bronze', 'shipment__history'), except=["stop", "__as_of", "__until"])}},
    coalesce(cs.corrected_stop*1000, s.stop) as stop,
    cs.shipment_id is not null as stop_correction_attempted,
    cs.corrected_stop is not null as stop_correction_performed,
    case
      when cs.corrected_stop is not null then cs.corrected_stop*1000 - s.stop
      else null
    end as stop_correction_delta
  from
    shipment_current s
    left join {{ source('prod_bronze', 'shipment_corrected_stop') }} cs on s.id = cs.shipment_id
),
shipment_silver_inner as (
  select
    c.name company_name,
    s.id,
    s.name,
    s.description,
    s.start,
    s.stop,
    s.stop is not null as has_stopped,
    (s.stop - s.start)/86400000 duration_days,
    s.origin_id,
    s.destination_id,
    s.insured_value_id,
    s.goods,
    gm.target goods_category,
    s.company_id,
    coalesce(s.stopped_by_gateway, false) stopped_by_gateway,
    coalesce(s.auto_generated, false) auto_generated,
    to_timestamp(start / 1000) departed_at,
    date_part('hour', to_timestamp(start/1000)) start_hour_utc,
    date_part('hour', to_timestamp(start/1000) - interval '5' hour) cdt_start_hour,
    to_timestamp(stop / 1000) arrived_at,
    date_part('hour', to_timestamp(stop/1000)) stop_hour_utc,
    date_part('hour', to_timestamp(stop/1000) - interval '5' hour) cdt_stop_hour,
    to_timestamp(start / 1000) start_date_time,
    to_timestamp(stop / 1000) end_date_time,
     date_part(
      'month',
        to_timestamp(start / 1000)
    ) departure_month,
    date_part(
      'year',
        to_timestamp(start / 1000)
    ) departure_year,
    date_part(
      'month',
        to_timestamp(stop / 1000)
    ) arrival_month,
    date_part(
      'year',
        to_timestamp(stop / 1000)
    ) arrival_year,
    o.name origin,
    d.name destination,
    s.stop_correction_attempted,
    s.stop_correction_performed,
    s.stop_correction_delta,
    s.identifiers : billOfLading as bill_of_lading,
    s.identifiers : containerNumber as container_number,
    s.identifiers : purchaseOrder as purchase_order,
    s.identifiers : airWaybill as air_waybill,
    s.identifiers : advancedShipNotice as advanced_ship_notice,
    s.updated_at,
    s.created_at
  from
    with_corrected_stop as s
    left join {{ ref('company') }} c  on s.company_id = c.id
    left join {{ ref('waypoint') }} o on s.origin_id = o.id
    left join {{ ref('waypoint') }} d on s.destination_id = d.id
    left join {{ source('prod_bronze', 'shipment__goods_mapping') }} gm on s.goods = gm.source
  where
    s.company_id not in (select id from {{ source('prod_bronze', 'test_company_id') }})
    -- Exclude old records.
    and start > unix_timestamp('2018-01-01T00:00:00Z'::timestamp) * 1000
    -- Exclude short (or negative) durations.
    -- and (stop is null or stop - start >= 3600*1000)
    {%- if is_incremental() %}
    and s.updated_at > (SELECT max(updated_at) FROM {{ this }})
    {%- endif %}
),
middle as (
  select
    *,
    {{ origin_to_country('origin') }} as origin_country,
    {{ destination_to_country('destination') }} as destination_country
  from
    shipment_silver_inner
),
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
      --gh companies
      when company_name like '%JSI Niger%' and origin like '%DRSP Dosso%' and destination like '%DS Tibiri%' then 'truck'
      when company_name like '%JSI Niger%' and origin like '%DRSP Dosso%' and destination like '%DS Dogondoutchi%' then 'truck'
      when company_name like '%JSI Niger%' and origin like '%Direction des Immunisations%' and destination like '%DRSP Dosso%' then 'truck'
      when company_name like '%JSI Niger%' and origin like '%DRSP Dosso%' and destination like '%DS Boboye%' then 'truck'
      when company_name like '%JSI Niger%' and origin like '%DRSP Tillaberi%' and destination like '%DS Ouallam%' then 'truck'
      when company_name like '%JSI Niger%' and origin like '%DRSP Dosso%' and destination like '%DS Dioundiou%' then 'truck'
      when company_name like '%JSI Niger%' and origin like '%DRSP Dosso%' and destination like '%DS Gaya%' then 'truck'
      when company_name like '%JSI Niger%' and origin like '%DRSP Dosso%' and destination like '%DS Falmey%' then 'truck'
      when company_name like '%JSI Niger%' and origin like '%DRSP Dosso%' and destination like '%DS Loga%' then 'truck'
      when company_name like '%JSI Niger%' and origin like '%Direction des Immunisations%' and destination like '%DRSP Tillaberi%' then 'truck'
      when company_name like '%JSI Niger%' and origin like '%DRSP Dosso%' and destination like '%DS Dosso Ville%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%Addis Ababa%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Odolla health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Tula P.Hospital%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Gobe health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Meiro Kebado health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Shambel kadir health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%ToshIne health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Taratu health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Boroo  health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Gasara Kuwe health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Meti health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Soka Sonicho health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Abaya zuria health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Edo HC%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Danama banko health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Rophi health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Lamarada Health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Wele Magado health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Tulla health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Daye health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Hare chafa health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Allo health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Osse health center%' then 'truck'
      when company_name like '%Ethiopia FiT%' and origin like '%EPSA Hawassa Hub%' and destination like '%Gajaba health center%' then 'truck'
      when company_name like '%Central PEV MSAS%' and origin like '%PEV Hopital Fann%' and destination like '%gional Ziguinchor%' then 'truck'
      when company_name like '%Central PEV MSAS%' and origin like '%PEV Hopital Fann%' and destination like '%gional Saint Louis%' then 'truck'
      when company_name like '%Central PEV MSAS%' and origin like '%PEV Hopital Fann%' and destination like '%gional Matam%' then 'truck'
      when company_name like '%Central PEV MSAS%' and origin like '%PEV Hopital Fann%' and destination like '%gional Diourbel%' then 'truck'
      when company_name like '%Central PEV MSAS%' and origin like '%PEV Hopital Fann%' and destination like "%Régional Kédougou%" then 'truck'
      when company_name like '%Central PEV MSAS%' and origin like '%PEV Hopital Fann%' and destination like '%gional Kolda%' then 'truck'
      when company_name like '%Central PEV MSAS%' and origin like '%PEV Hopital Fann%' and destination like '%Regional Thi%' then 'truck'
      when company_name like '%Central PEV MSAS%' and origin like '%PEV Hopital Fann%' and destination like '%PEV Hopital Fann%' then 'truck'
      when company_name like '%Ivoire DCPEV%' and origin like '%DEPOT DCPEV TREICHVILLE%' and destination like '%Anyama-Adobo Est-Abodo%' then 'truck'
      when company_name like '%Ivoire DCPEV%' and origin like '%DEPOT DCPEV TREICHVILLE%' and destination like '%Divo-Gagnoa-Soubr%' then 'truck'
      when company_name like '%Ivoire DCPEV%' and origin like '%DEPOT DCPEV TREICHVILLE%' and destination like '%Abidjan%' then 'truck'
      when company_name like '%Ivoire DCPEV%' and origin like '%DEPOT DCPEV TREICHVILLE%' and destination like '%Pourt Bouet-Koumassi%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like "%gional de l'Est%" then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%Depot PEV Bobo Dioulasso%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%gional du Centre Est%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%egional du Plateau Central%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%gional du Sud Ouest%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%gional de la boucle du Mouhoun%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%PEV region du Centre%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%PEV District de Gourcy%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%PEV Centre SUD%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%gional du Sahel%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%gional des Cascades%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%PEV District de Yako%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%PEV Centre Ouest%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%gional du Nord%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot central Ouaga%' and destination like '%gional du Centre Sud%' then 'truck'
      when company_name like '%Burkina Faso%' and origin like '%Depot PEV Bobo Dioulasso%' and destination like '%Depot PEV region du Centre%' then 'truck'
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
  from
    middle
),
cdt_tod_labels as (
  select
    *,
    case
      when cdt_start_hour < 12 then 'morning'
      when cdt_start_hour >= 12 and cdt_start_hour < 18 then 'afternoon'
      when cdt_start_hour >= 18 then 'evening'
    else 'error'
    end cdt_start_tod,
    case
      when cdt_stop_hour < 12 then 'morning'
      when cdt_stop_hour >= 12 and cdt_stop_hour < 18 then 'afternoon'
      when cdt_stop_hour >= 18 then 'evening'
    else 'error'
    end cdt_end_tod
  from
    conveyance
),
cleaned as (
  select
    *,
    case
      when goods is null and company_name like '%AquaChile%' then 'Fresh Seafood'
      when goods is null and company_name like '%Slade%' then 'Seafood'
      when goods is null and company_name like '%Northline%' then 'Seafood'
      when goods_category like '%Unknown%' and company_name like '%Northline%' then 'Seafood'
      when goods_category like '%Unknown%' and company_name like '%Blue Harvest%' then 'Seafood'
      when goods like '%Frozen%' and company_name like '%Slade%' then 'Frozen Seafood'
      when goods_category like '%Unknown%' and company_name like '%ULTCO%' then 'Seafood'
      when goods is null and company_name like '%Acme Smoked Fish%' then 'Seafood'
      when goods is null and company_name like '%Seafood%' then 'Seafood'
      when goods is null and company_name like '%Dalian Changyu%' then 'Frozen Seafood'
      when goods is null and company_name like '%PT Prima Sari%' then 'Frozen Seafood'
      when goods is null and company_name like '%Fortune Fish%' then 'Seafood'
      when goods is null and company_name like '%FIT Uganda%' then 'Medical Supplies'
      when goods is null and company_name like '%Cargill%' then 'Dry Goods'
      when goods is null and company_name like '%PEV-MINSANTE Cameroun%' then 'Vaccines'
      when goods is null and company_name like '%Wellfleet Shellfish Company%' then 'Seafood'
      when goods is null and company_name like '%Samherji%' then 'Fresh Seafood'
      when goods like '%Fresh%' and company_name like '%Samherji%' then 'Fresh Seafood'
      when goods is null and company_name like '%Cozy Harbor%' then 'Seafood'
      when goods is null and company_name like '%Tri Marine%' then 'Frozen Seafood'
      when goods is null and company_name like '%Seafresh%' then 'Frozen Seafood'
      when goods_category like '%Unknown%' and company_name like '%Seafresh%' then 'Frozen Seafood'
      when goods is null and company_name like '%Western Edge Seafood%' then 'Frozen Seafood'
      when goods is null and company_name like '%RGE Compound%' then 'Seafood'
      when goods is null and company_name like '%Stavis%' then 'Seafood'
      when goods_category like '%Unknown%' and company_name like '%Seafood Exchange%' then 'Seafood'
      when goods_category like '%Unknown%' and company_name like '%Central PEV MSAS%' then 'Vaccines'
      when company_name like '%Vinh Hoan%' then 'Frozen Seafood'
      when company_name like '%Zhangzhou%' then 'Frozen Seafood'
      when goods like '%REFRIGERATED SEAFOOD%' then 'Seafood'
      when goods like '%FROZEN RAW & COOKED PEELED, RAW SHRIMP SKEWERS AND SUSHI%' then 'Frozen Seafood'
      when goods like '%FROZEN RAW PEELED%' then 'Frozen Seafood'
      when goods like '%FROZEN RAW & COOKED PEELED%' then 'Frozen Seafood'
      when goods like '%Frozen%' and company_name like '%Milarex%' then 'Frozen Seafood'
      when goods like '%Frozen%' and company_name like '%Noordzee%' then 'Frozen Seafood'
      when goods like '%produce%' and company_name like '%Restaurant Depot%' then 'Produce'
      when goods like '%Produce%' and company_name like '%Restaurant Depot%' then 'Produce'
      when goods like '%frozen%' and company_name like '%Restaurant Depot%' then 'Frozen'
      when goods like '%FROZEN%' and company_name like '%Restaurant Depot%' then 'Frozen'
      when goods is null and company_name like '%Regal Springs%' then 'Seafood'
      when goods is null and company_name like '%Seattle Fish%' then 'Seafood'
      when goods is null and company_name like '%Niceland%' then 'Seafood'
      when goods is null and company_name like '%Seafood Exchange%' then 'Seafood'
      when goods is null and company_name like '%Sucafina%' then 'Dry Goods'
      when goods is null and company_name like '%PATH%' then 'Medical Supplies'
      when goods is null and company_name like '%Action Sociale du S%' then 'Medical Supplies'
      when goods_category like '%Dry%' then 'Dry Goods'
      else goods_category
    end as goods_category_cleaned
  from
    cdt_tod_labels
), 
locations as (
  select
    c.*,
    ol.latitude origin_lat,
    ol.longitude origin_long,
    oa.street_address origin_street_address,
    oa.locality origin_locality,
    oa.region origin_region,
    oa.postal_code origin_postal_code,
    oa.country origin_country_abbrev,
    dl.latitude destination_lat,
    dl.longitude destination_long,
    da.street_address destination_street_address,
    da.locality destination_locality,
    da.region destination_region,
    da.postal_code destination_postal_code,
    da.country destination_country_abbrev
  from
    cleaned c
    --origin join of locations first 
  left join {{ref('place')}} og on c.origin_id = og.id
  left join {{ref('location')}} ol on og.location_id = ol.id
  left join {{ref('address')}} oa on ol.address_id = oa.id
  --now destination join of locations
  left join {{ref('place')}} dg on c.destination_id = dg.id
  left join {{ref('location')}} dl on dg.location_id = dl.id
  left join {{ref('address')}} da on dl.address_id = da.id
),
deduplicated as (
  select
    *,
    row_number() over (partition by origin_id, destination_id, start, stop, company_id order by updated_at asc) as row_num
  from
    locations
)
select
  `id`,
  `company_name`,
  `name`,
  `description`,
  `start`,
  `stop`,
  `has_stopped`,
  `duration_days`,
  `origin_id`,
  `origin_lat`,
  `origin_long`,
  `origin_street_address`,
  `origin_locality`,
  `origin_region`,
  `origin_postal_code`,
  `origin_country_abbrev`,
  `destination_id`,
  `destination_lat`,
  `destination_long`,
  `destination_street_address`,
  `destination_locality`,
  `destination_region`,
  `destination_postal_code`,
  `destination_country_abbrev`,
  `insured_value_id`,
  `goods`,
  `goods_category_cleaned`,
  `company_id`,
  `stopped_by_gateway`,
  `auto_generated`,
  `departed_at`,
  `start_hour_utc`,
  `cdt_start_hour`,
  `arrived_at`,
  `stop_hour_utc`,
  `cdt_stop_hour`,
  `start_date_time`,
  `end_date_time`,
  `departure_month`,
  `departure_year`,
  `arrival_month`,
  `arrival_year`,
  `origin`,
  `destination`,
  `stop_correction_attempted`,
  `stop_correction_performed`,
  `stop_correction_delta`,
  `bill_of_lading`,
  `container_number`,
  `purchase_order`,
  `air_waybill`,
  `advanced_ship_notice`,
  `origin_country`,
  `destination_country`,
  `conveyance_1`,
  `cdt_start_tod`,
  `conveyance_2`,
  `cdt_end_tod`,
  `created_at`,
  `updated_at`
from
  deduplicated
where row_num = 1

