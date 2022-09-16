
-- for some godforsaken reason i cannot join this query onto the
-- gavi_dos_storage_devices. it just doesn't want to. the
-- gavi_dos_shipment_temp_readings is just fine and everything else is identical
-- but for the shipment device vs. storage device. so whatever i'm leaving it
-- for now.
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
        cp.created_at,
        cp.container_type,
        cp.container_name,
        cp.place1_name as group1_name,
        cp.place1_type as group1_type,
        cp.place2_id as group2_id,
        cp.place2_name as group2_name,
        cp.place2_type as group2_type,
        cp.place3_name as group3_name,
        cp.place3_type as group3_type
    from
        {{ref('company')}} c
        join {{ref('device')}} d on c.id = d.company_id
        join {{ref('device_data')}} dd on d.id = dd.device_id
        join {{ref('gavi_dos_storage_devices')}} gs on dd.device_id = gs.device_id
        join {{ref('container_place')}} cp on gs.container_id = cp.container_id
    where
        d.id in (
            select
                device_id
            from
                {{ref('gavi_dos_storage_devices')}}
        )
    and dd.temperature is not null
    and dd.recorded_at > '2022-01-01'
    and dd.recorded_at > cp.created_at
)
select distinct * from storage_inner

