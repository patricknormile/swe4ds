
--for some godforsaken reason i cannot join this query onto the gavi_dos_storage_devices.
--it just doesn't want to. the gavi_dos_shipment_temp_readings is jsut fine and everything
--else is identical but for the shipment device vs. storage device. so whatever i'm leaving it for now.
with storage_inner as (
    select
        c.name company_name,
        c.id company_id,
        gs.country_grant,
        gs.device_id,
        gs.container_id,
        dd.temperature,
        dd.recorded_at,
        dd.year_month,
        cg.created_at,
        cg.container_type,
        cg.container_name,
        cg.group1_name,
        cg.group1_type,
        cg.group2_id,
        cg.group2_name,
        cg.group2_type,
        cg.group3_name,
        cg.group3_type
    from
        {{ref('company')}} c
        join {{ref('device')}} d on c.id = d.company_id
        join {{ref('device_data')}} dd on d.id = dd.device_id
        join {{ref('gavi_dos_storage_devices')}} gs on dd.device_id = gs.device_id
        join {{ref('container_group')}} cg on gs.container_id = cg.container_id
    where
        d.id in (
            select
                device_id
            from
                {{ref('gavi_dos_storage_devices')}}
        )
    and dd.temperature is not null
    and dd.recorded_at > '2022-01-01'
    and dd.recorded_at > cg.created_at
)
select distinct * from storage_inner

