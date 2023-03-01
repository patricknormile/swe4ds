with
source as (
    select * from {{ source('prod_bronze', 'device_data') }}
)

,latest as (
    select
        *
    from
        source
    where
    {%- if is_incremental() %}
        {# -- Filter to ingested since last incremental run. #}
        d.ingested_at >= (select max(ingested_at) from {{ this }})
        {#
        -- Restrict to the last 3 months of partitions. This will ensure that data uploaded no more than
        -- 3 months after it is captured will be retained.
        #}
        and d.year_month >= date_format((select max(ingested_at) - interval '3' month from {{ this }}), 'yyyyMM')
        {%- else %}
        {# -- Filter out unrealistic dates. #}
        d.year_month >= '201801'
        {%- endif %}
)

,filtered as (
    select
        d.*
    from
        latest as d
    where
        -- Filter out test devices.
        d.device_id not in (select device_id from {{ source('prod_bronze', 'battery_test_device') }})
        -- filter out devices from test companies.
        and (
            exists (
                select 1
                from {{ref('device_container')}} as dc
                where
                    d.device_id = dc.device_id
                    and dc.associated_at <= d.event_datetime
                    and (dc.disassociated_at is null or d.event_datetime <= dc.disassociated_at)
            )
            or
            exists (
                select 1
                from {{ref('shipment_device')}} as sd
                where
                    d.device_id = sd.device_id
            )
        )
)

,enriched as (
    select
        year_month,
        pk,
        dd.device_id,
        `time` as recorded_at_ms,
        event_datetime as recorded_at,
        ingested_at,
        unix_timestamp(ingested_at)-(`time`/1000)::int as ingest_delay,
        timestamp(upload_time) as uploaded_at,
        upload_time-(`time`/1000)::int as upload_delay,
        case `type`
            when 0 then 'temperature reading'
            when 1 then 'humidity reading'
            when 2 then 'shock event summary'
            when 3 then 'battery reading - v2'
            when 4 then 'light reading'
            when 5 then 'battery reading - v1'
            when 6 then 'events'
            when 7 then 'epoch update event'
            when 8 then 'light event summary'
            when 9 then 'gps reading'
            when 10 then 'shipment reset request'
            when 11 then 'shipment ended via switch'
            when 12 then 'silent mode toggled'
            when 13 then 'switch/temp failsafe activated'
            when 14 then 'gps blackout ended'
            when 15 then 'battery + temperature reading'
            when 30 then 'gps metrics'
            when 31 then 'system metrics'
            when 34 then 'temperature + humidity + light reading'
            when 35 then 'temperature + humidity reading'
            else 'invalid_type'
        end as record_type,
        `type` in (0, 15, 34, 35) as has_temperature,
        `type` in (1, 34, 35) as has_humidity,
        `type` in (4, 34) as has_light,
        case
            when decode(tag, 'UTF-8') = 'frigga' then
                tp_profiles.profile_id
            when dd.profile_id is null then
                null
            else
            -- profile_id is stored as a signed integer, but it should be interpreted as
            -- an unsigned integer whose 8-digit hex representation matches some hex
            -- profile_id.
                lower(case
                    when dd.profile_id < 0 then substr(conv(dd.profile_id::string, 10, 16), 9, 8)
                    else lpad(conv(dd.profile_id::string, 10, 16), 8, '0')
                end)
        end as profile_id,
        temperature,
        humidity,
        lux,
        shock_avg_above_thresh,
        shock_peak_mag,
        shock_dur_above_thresh,
        shock_mag_thresh,
        battery as battery_mv,
        switch_to_storage as evt_mode_switch_to_storage,
        switch_to_shipment as evt_mode_switch_to_shipment,
        button_pressed as evt_button_pressed,
        storage_mode as evt_device_mode_to_storage,
        shipment_mode as evt_device_mode_to_shipment,
        prev_time as epoch_update_previous_time,
        current_uptime as epoch_update_current_uptime,
        previous_uptime as epoch_update_previous_uptime,
        case light_event_type
            when 0 then 'high'
            when 1 then 'low'
            else null
        end as light_evt_threshold_crossed,
        light_event_time as light_evt_timestamp,
        light_reading as light_evt_reading,
        uptime as sys_uptime,
        shipment_time as sys_shipment_mode_time,
        voltage as sys_battery_voltage,
        ble_count as sys_ble_connection_count,
        ble_time as sys_ble_connection_time,
        ble_advert_count as ble_advert_count,
        temp_hum_readings as sys_temp_hum_readings,
        light_readings as sys_light_readings,
        shock_count as sys_shock_count,
        shock_time as sys_shock_time,
        shock_enabled_time as sys_shock_enabled_time,
        led_time as sys_led_on_time,
        flash_write_count as sys_spi_flash_write_count,
        latitude as gps_latitude,
        latitude, -- deprecated
        longitude as gps_longitude,
        longitude, -- deprecated
        elevation as gps_elevation,
        course as gps_course,
        heading as gps_heading,
        speed as gps_speed,
        location_accuracy as gps_location_accuracy,
        external_temperature as gps_external_temperature,
        gps_timestamp,
        gps_time_accuracy_estimate,
        gps_fix_request as gps_fix_request_flags,
        case gps_fix_type
            when 0 then 'No Fix'
            when 1 then 'Dead Reckoning'
            when 2 then '2D'
            when 3 then '3D'
            when 4 then 'GNSS + Dead Reckoning'
            when 5 then 'Time Only'
            when 255 then 'Fix Started / Pending'
            else null
        end as gps_fix_type,
        case shipment_reset
            when 0 then false
            when 1 then true
            else null
        end as shipment_reset_succeeded,
        concat_ws(
            '-',
            decode(substr(shipment_reset_user, 1, 8), 'UTF-8'),
            decode(substr(shipment_reset_user, 9, 4), 'UTF-8'),
            decode(substr(shipment_reset_user, 13, 4), 'UTF-8'),
            decode(substr(shipment_reset_user, 17, 4), 'UTF-8'),
            decode(substr(shipment_reset_user, 21, 12), 'UTF-8')
        ) as shipment_reset_user_id,
        shipment_switch as shipment_ended_via_switch,
        decode(tag, 'utf-8') as tag,
        case
            {#
                This appears to be the sentinel value used to designate that a device entered silent mode.
                The documented sentinel value is 0xFFFFFF, or -1 when interpreted as a signed 32-bit integer,
                However, the Go code that does the decoding converts seconds to milliseconds, so this sentinel
                becomes (-1)*1000 = -1000.
            #}
            when time_in_silent_mode is not null then time_in_silent_mode = -1000
        end as entered_silent_mode,
        case
            when time_in_silent_mode is null then null
            when time_in_silent_mode = -100 then 0
            else {{ true_bigint_from_unsigned_int('time_in_silent_mode') }}
        end as time_in_silent_mode,
        case
            when decode(tag, 'UTF-8') = 'frigga' then 'frigga'
            else 'parsyl'
        end as vendor_name
    from
        filtered as dd
        left outer join {{ ref('thirdparty_device') }} tp_profiles ON dd.device_id = tp_profiles.device_id
)

,locality as (
    select
        d.*,
        ,coalesce(h3_idx.locality_hk, 0) as locality_key
    from
        enriched as d
        left join {{ source('locality', 'idx_h3_r8') }} as h3_idx on h3_longlatash3(d.gps_longitude, d.gps_latitude, 8) = h3_idx.h3_cell_id
)

select * from locality

