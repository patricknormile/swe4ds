select 
    shipment_id,
    product,
    POL_clean as pol,
    POL_ETD as pol_etd,
    shipper_clean as shipper,
    vessel_clean as vessel,
    Emb_line as loads_shipments,
    Destino_final as pod_final_destination,
    POD_ETA as pod_eta,
    Region_POD as pod_region,
    direct as direct_or_transhipment,
    case when equipo like '40%' then 1 else 0 end as container_40ft,
    case when (equipo like '%RF' or equipo like '%FR') then 'RF'
         when (equipo like '%RF AC') then 'RF AC'
         when (equipo like '%STD DRY') then 'STD DRY'
         when (equipo like '%HC DRY') then 'HC DRY'
         else 'OT' 
    end as container_type,
    Atmosfera as atmosphere_control,
    Vent as ventilation_percentage,
    Vent_CBM as ventilation_cubic_meters,
    co2,
    o2,
    `temp` as temperature,
    'ship' as conveyance,
    clm_line_counter_All_rate as claim_opened_probability,
    clm_line_counter_Pagado_rate + clm_line_counter_Recupero_rate as claim_paid_probability,
    clm_line_counter_Judicial_rate + clm_line_counter_Siniestro_rate as claim_investigation_probability,
    clm_line_counter_Finalizado_rate as claim_rejected_probability
from {{ source('prod_bronze', 'arm_match_df_expanded')}}
where model = 'average_proba'
and equipo not in ('Arandano','Tarima','VEHICULO')