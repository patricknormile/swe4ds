select 
    shipment_id,
    product,
    POL_clean as POL,
    POL_ETD as POD_ETD,
    shipper_clean as shipper,
    vessel_clean as vessel,
    Emb_line as loads_shipments,
    Destino_final as POD_final_destination,
    POD_ETA,
    Region_POD as POD_region,
    direct as direct_or_transhipment,
    Atmosfera as atmosphere_control,
    Vent as ventilation_percentage,
    Vent_CBM as ventilation_cubic_meters,
    CO2,
    O2,
    'ship' as conveyance,
    clm_line_counter_All_rate as claim_opened_probability,
    clm_line_counter_Pagado_rate + clm_line_counter_Recupero_rate as claim_paid_probability,
    clm_line_counter_Judicial_rate + clm_line_counter_Siniestro_rate as claim_investigation_probability,
    clm_line_counter_Finalizado_rate as claim_rejected_probability
from {{ source('prod_bronze', 'arm_match_df_expanded')}}
where model = 'average_proba'