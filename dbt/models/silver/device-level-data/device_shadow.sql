with source as (

    select * from {{ source('aws_device_shadow', 'device_shadow') }}

),

renamed as (

    select
        blesp as bootloader_esp,
        blnordic as bootloader_nordic,
        cellapn as cell_apn,
        cellcarrier as cell_carrier,
        cellfw as cell_firmware_version,
        celloperator::int as cell_operator,
        cellsim as cell_sim,
        gateway_esp as firmware_version_esp,
        gateway_nordic as firmware_version_nordic,
        hw as hardware_version,
        case when locacc <> '99999' then locacc::float end as location_accuracy,
        case when locacc <> '99999' then loclat::float end as location_latitude,
        case when locacc <> '99999' then loclon::float end as location_longitude,
        from_unixtime(loctime::int) as last_gps_reading_at,
        thing_id as device_id

    from source

)

select * from renamed
