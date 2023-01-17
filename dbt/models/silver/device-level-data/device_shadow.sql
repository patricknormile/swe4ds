with initial_snapshot as (
    select
        `blEsp`,
        `blNordic`,
        `cellApn`,
        `cellCarrier`,
        `cellFw`,
        `cellOperator`,
        `cellSim`,
        `gateway_esp`,
        `gateway_nordic`,
        `hw`,
        `locAcc`,
        `locLat`,
        `locLon`,
        `locTime`,
        `thing_id` as device_id,
        to_timestamp('2023-01-11 00:00:00') as ingested_at
    from {{ source('aws_device_shadow', 'device_shadow_snapshot_20230112') }}
),

incremental_updates as (
    select
        `blEsp`,
        `blNordic`,
        `cellApn`,
        `cellCarrier`,
        `cellFw`,
        `cellOperator`,
        `cellSim`,
        `gateway_esp`,
        `gateway_nordic`,
        `hw`,
        `locAcc`,
        `locLat`,
        `locLon`,
        `locTime`,
        `device_id`,
        to_timestamp(sns_received_at) as ingested_at,
        row_number() over (partition by device_id, sns_received_at order by 1) as row_num
    from {{ source('aws_device_shadow', 'device_shadow_incremental') }}
    {% if is_incremental() %}
        where
            (
                year > (select max(year) from {{ this }})
            )
            or
            (
                year = (select max(year) from {{ this }})
                and month >= (select max(month) from {{ this }})
            )
    {% endif %}
),

incremental_updates_deduplicated as (
    select
        * except (row_num)
    from
        incremental_updates
    where
        row_num = 1
),

combined as (
    {% if not is_incremental() %}
    select * from initial_snapshot
    union all
    {% endif %}
    select * from incremental_updates_deduplicated
),

renamed as (

    select
        {{ dbt_utils.surrogate_key(['device_id', 'ingested_at']) }} as id,
        blEsp as bootloader_esp,
        blNordic as bootloader_nordic,
        cellApn as cell_apn,
        cellCarrier as cell_carrier,
        cellFw as cell_firmware_version,
        cellOperator::int as cell_operator,
        cellSim as cell_sim,
        gateway_esp as firmware_version_esp,
        gateway_nordic as firmware_version_nordic,
        hw as hardware_version,
        case when locAcc <> '99999' then locAcc::float end as location_accuracy,
        case when locAcc <> '99999' then locLat::float end as location_latitude,
        case when locAcc <> '99999' then locLon::float end as location_longitude,
        to_timestamp(locTime::int) as last_gps_reading_at,
        device_id,
        ingested_at,
        {# Partition columns #}
        extract(year from ingested_at) as year,
        extract(month from ingested_at) as month
    from combined
)

select * from renamed
