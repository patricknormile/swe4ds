{{
    config(
        materialized=('incremental'),
        unique_key='id'
    )
}}
with o_d_countries as (
  select
    *,
    {{ origin_to_country('origin') }} as origin_country,
    {{ destination_to_country('destination') }} as destination_country
  from
    {{ref('shipment_filtered')}}
  {%- if is_incremental() %}
  where
    updated_at > (SELECT max(updated_at) FROM {{ this }})
  {%- endif %}
),
conveyance as (
  select
    *,
    case
      when company_name like '%Afritex%' then 'truck'
      when company_name like '%Alimex%' then 'ocean marine'
      when company_name like '%Amanda Seafood%' then 'ocean marine'
      when company_name like '%Arnarlax%' then 'air'
      when company_name like '%Ascot%' then 'old'
      when company_name like '%Asian Pacific%' then 'ocean marine'
      when company_name like '%Asian Pacific%' and origin like '%Lineage%' and destination like '%Araho%' then 'truck'
      when company_name like '%AquaChile%' then 'air'
      when company_name like '%Australis%' and origin like '%Chile%' and destination like '%MIT%' then 'air'
      when company_name like '%Block Distillery%' then 'old'
      when company_name like '%Blue Ocean%' then 'old'
      when company_name like '%Bornstein%' then 'old'
      when company_name like '%Braz Fruit%' then 'truck'
      when company_name like '%Capsen SA%' then 'ocean marine'
      when company_name like '%Cargill%' then 'ocean marine'
      when company_name like '%Commodity Connect%' then 'ocean marine'
      when company_name like '%Costco%' then 'old'
      when company_name like '%Cozy Harbor%' then 'old'
      when company_name like '%CyberFreight%' and origin like '%Germany%' and destination like '%Malawi%' then 'air'
      when company_name like '%Dalian%' then 'ocean marine'
      when company_name like '%Devi Sea Foods%' then 'ocean marine'
      when company_name like '%Di Stefano%' then 'truck'
      when company_name like '%DigiFresh%' then 'old'
      when company_name like '%Eion%' then 'old'
      when company_name like '%Empacadora San Lorenzo%' then 'ocean marine'
      when company_name like '%Enstructure%' then 'old'
      when company_name like '%Eurofins%' then 'old'
      when company_name like '%Family Jones%' then 'old'
      when company_name like '%Foa%' then 'old'
      when company_name like '%Fonterra%' then 'old'
      when company_name like '%Fruitways%' then 'ocean marine'
      when company_name like '%ksson sf%' then 'air'
      when company_name like '%Huber%' then 'old'
      when company_name like '%Health Coalition%' then 'truck'
      when company_name like '%Helvetia%' then 'old'
      when company_name like '%Honey Smoked Fish%' then 'truck'
      when company_name like '%Hortifruit%' then 'ocean marine'
      when company_name like '%Hidden Fjord%' then 'old'
      when company_name like '%Hudson Structured%' then 'air'
      when company_name like '%IcelandAir%' then 'air'
      when company_name like '%Industrias Martec%' then 'old'
      when company_name like '%Inksaberries%' then 'truck'
      when company_name like '%International Medical Corps%' then 'old'
      when company_name like '%JMC Fruits%' then 'truck'
      when company_name like '%Kountable%' then 'old'
      when company_name like '%Lift Freight%' then 'old'
      when company_name like '%Lyon%' then 'old'
      when company_name like '%MaxQ%' then 'old'
      when company_name like '%MIT%Miami%' then 'truck'
      when company_name like '%Monte Alto Fruit%' then 'ocean marine'
      when company_name like '%Nature%SunGrown%Foods%' then 'ocean marine'
      when company_name like '%Northline Seafoods%' then 'ocean marine'
      when company_name like '%Niceland%' then 'air'
      when company_name like '%NW Distribution%' then 'old'
      when company_name like '%PFSCM%' then 'air'
      when company_name like '%Pangea%' then 'old'
      when company_name like '%Penn Cove%' then 'old'
      when company_name like '%Pangea Shellfish%' then 'old'
      when company_name like '%Penn Cove%' then 'old'
      when company_name like '%Potatoes%' then 'old'
      when company_name like '%QUESERÍAS ENTREPINARES, S.A.U.%' then 'old'
      when company_name like '%Quirch Foods%' then 'truck'
      when company_name like '%Rappahannock%' then 'old'
      when company_name like '%Riverence%' then 'old'
      when company_name like '%Regal Springs%' and origin like '%Honduras%' and destination like '%Jessup%' then 'air'
      when company_name like '%Regal Springs%' and origin like '%Honduras%' and destination like '%MIT%' then 'air'
      when company_name like '%Regal Springs%' and origin like '%Honduras%' and destination like '%Chicago%' then 'air'
      when company_name like '%Regal Springs%Indonesia%' then 'ocean marine'
      when company_name like '%SafetyCulture%' then 'old'
      when company_name like '%Samherji%' then 'air'
      when company_name like '%Seattle Fish%' then 'old'
      when company_name like '%Slade%' and origin like '%Iceland%' and destination like '%Boston%' then 'air'
      when company_name like '%Slade%' and origin like '%Hafnarfjordur%' and destination like '%Boston%' then 'air'
      when company_name like '%Slade Gorton (year 1)%' then 'old'
      when company_name like '%Sucden%' then 'old'
      when company_name like '%Supreme%Crab%Seafood%' then 'truck'
      when company_name like '%ULTCO%' and origin like '%Iceland%' and destination like '%KEF%' then 'air'
      when company_name like '%Fisher King%' then 'ocean marine'
      when company_name like '%Fortune Fish%' then 'truck'
      when company_name like '%Golden Alaska%' then 'ocean marine'
      when company_name like '%Het Urker%' then 'ocean marine fast boat'
      when company_name like '%IG International%' then 'ocean marine'
      when company_name like '%Iceland Westfjords%' then 'air'
      when company_name like '%Jiangmen Zhenye%' then 'ocean marine'
      when company_name like '%Maoming%' then 'ocean marine'
      when company_name like '%Meateor%' then 'ocean marine'
      when company_name like '%Milarex%' then 'ocean marine'
      when company_name like '%Multi-X%' then 'ocean marine'
      when company_name like '%Noordzee%' then 'ocean marine'
      when company_name like '%PT Prima Sari%' then 'ocean marine'
      when company_name like '%PT Toba Surimi%' then 'ocean marine'
      when company_name like '%PT%Bumi%' then 'ocean marine'
      when company_name like '%PT%Pan%' then 'ocean marine'
      when company_name like '%Prairie Farms%' then 'old'
      when company_name like '%Qingdao%' then 'ocean marine'
      when company_name like '%QuadScore%' then 'old'
      when company_name like '%Regal Springs%' and origin like '%Honduras' and destination like '%Medley%' then 'ocean marine'
      when company_name like '%Regal Springs%' and origin like '%Jakarta%' then 'ocean marine'
      when company_name like '%RGE Compound%' then 'ocean marine'
      when company_name like '%River City%' then 'ocean marine'
      when company_name like '%Scott Brothers%' then 'truck'
      when company_name like '%Seafood Exchange%' then 'ocean marine'
      when company_name like '%Sinavor%' then 'ocean marine'
      when company_name like '%Seafresh%' then 'ocean marine'
      when company_name like '%Seaborn%' then 'ocean marine fast boat'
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
      when company_name like '%Sysmex%' and origin like '%Germany%' and destination like '%Uganda%' then 'air'
      when company_name like '%Sysmex%' and origin like '%Germany%' and destination like '%Benin%' then 'air'
      when company_name like '%Tri Marine%' then 'ocean marine'
      when company_name like '%ULTCO%' and destination like '%Jessup%' then 'ocean marine fast boat'
      when company_name like '%ULTCO%' and destination like '%Boston%' then 'ocean marine fast boat'
      when company_name like '%ULTCO%' and destination like '%Los Angeles%' then 'ocean marine fast boat'
      when company_name like '%ULTCO%' and destination like '%Araho%' then 'ocean marine fast boat'
      when company_name like '%ULTCO%' and destination like '%Toronto%' then 'ocean marine fast boat'
      when company_name like '%ULTCO%' and destination like '%New Jersey%' then 'ocean marine'
      when company_name like '%Uniproducers%' then 'air'
      when company_name like '%UNDP Trial%' then 'old'
      when company_name like '%Vinh Hoan%' then 'ocean marine'
      when company_name like '%Western Edge%' then 'ocean marine'
      when company_name like '%White Tale%' then 'old'
      when company_name like '%Zhangzhou%' then 'ocean marine'
      when company_name like '%Acme Smoked Fish%'  then 'truck'
      when company_name like '%Blue Harvest%' then 'truck'
      when company_name like '%Go Green%' then 'truck'
      when company_name like '%KEHE%' then 'truck'
      when company_name like '%Pacific Sustainable Seafood%'  then 'truck'
      when company_name like '%Restaurant Depot%'  then 'truck'
      when company_name like '%Vita%'  then 'truck'
      when company_name like '%Wellfleet Shellfish%' then 'truck'
      when company_name like '%Regal Springs%' and origin like '%Mexico%' and destination like '%Los Angeles%'  then 'truck'
      when company_name like '%Regal Springs%' and origin like '%Mexico%' and destination like '%Laredo%'  then 'truck'
      when company_name like '%ULTCO%' and origin like '%Iceland%' and destination like '%Seattle%' then 'air'
      when company_name like '%ULTCO%' and origin like '%Iceland%' and destination like '%Shamrock%' then 'air'
      when company_name like '%Whitecap Seafoods%' then 'ocean marine'
      when company_name like '%YANTAI%CHENYANG%FOOD%CO%' then 'ocean marine'
      --gh companies
      when company_name like '%Capsen%' and origin like '%Dakar%' then 'boat'
      when company_name like '%Central PEV MSAS%' then 'truck'
      when company_name like '%Burkina Faso DPV%' then 'truck'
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
      else null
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
      else null
    end conveyance_2
  from
    o_d_countries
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
with_locations as (
  select
    c.*,
    ol.latitude origin_lat,
    ol.longitude origin_lon,
    oa.street_address origin_street_address,
    oa.locality origin_locality,
    oa.region origin_region_full,
    oa.postal_code origin_postal_code,
    oa.country origin_country_code,
    og.`type` origin_type,
    dl.latitude destination_lat,
    dl.longitude destination_lon,
    da.street_address destination_street_address,
    da.locality destination_locality,
    da.region destination_region_full,
    da.postal_code destination_postal_code,
    da.country destination_country_code,
    dg.`type` destination_type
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
has_temp_boolean as (
    select
        s.id shipment_id,
        any(dd.has_temperature) has_data
    from with_locations s
    left join {{ref('shipment_device')}} sd on s.id = sd.shipment_id
    left join {{ref('device_data')}} dd on sd.device_id = dd.device_id
    group by s.id
),
auto_od as (
 select
    sh.shipment_id,
    any(sh.client_id is not null and sh.origin_id is not null) auto_origin,
    any(sh.client_id is not null and sh.destination_id is not null) auto_destination
 from {{ref('shipment_history')}} sh
 group by
    sh.shipment_id
),
commodity_check as (select
    s.id shipment_id,
    case
      when (s.goods is not null
      or s.goods_category_cleaned is not null
      or any(dp.profile_type is not null))
      then true
      else false end as has_commodity
  from
    with_locations s
    join {{ref('shipment_device')}} sd on s.id = sd.shipment_id
    left join {{ ref('device_profile') }} dp on sd.device_id = dp.device_id
  group by
    s.id,
    s.goods,
    s.goods_category_cleaned
  ),

  excursion_check as (
    select
      s.id shipment_id,
      case
        when any(te.exc_id is not null) then true else false
      end as had_excursion
    from
      with_locations s
    join
      {{ ref('shipment_device') }} sd on s.id = sd.shipment_id
    left join
      {{ ref('temperature_excursion') }} te on sd.device_id = te.device_id
    group by
      s.id

  ),

join_boolean_fields as (
select
    s.*,
    h.has_data,
    a.auto_origin,
    a.auto_destination,
    c.has_commodity,
    e.had_excursion,
    'parsyl' as data_source
from
    with_locations s
left join has_temp_boolean h on s.id = h.shipment_id
left join auto_od a on s.id = a.shipment_id
left join commodity_check c on s.id = c.shipment_id
left join excursion_check e on s.id = e.shipment_id
)

select
  *
from
  join_boolean_fields
