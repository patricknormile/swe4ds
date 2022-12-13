{{
    config(
        materialized=('incremental'),
        unique_key='row_id'
    )
}}
with base_union as ({{ dbt_utils.union_relations(

    relations=[ref('shipment_staging'), ref('arm_staging'), ref('skycell_staging'), ref('carrier_staging')], 
    exclude = ["duration_days", "duration_hours", "start_date_time", "end_date_time", "stop_correction_attempted", "stop_correction_performed",
    "stop_correction_delta", "conveyance_2" ]

) }})

select * except(_dbt_source_relation) from base_union
