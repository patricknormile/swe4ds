{{
    config(
        materialized=('incremental' if target.name == 'prod' else 'view'),
        partition_by=['year_month'],
        unique_key='pk'
    )
}}
WITH changed_rows AS (
    SELECT
        d.*
    FROM
        {{ source('prod_bronze', 'device_data') }} AS d
    WHERE
        -- Filter out test devices.
        d.device_id NOT IN (SELECT device_id FROM {{ source('prod_bronze', 'battery_test_device') }})
        -- Filter out devices from test companies.
        AND (
            EXISTS (
                SELECT 1
                FROM {{ref('device_container')}} AS dc
                WHERE
                    d.device_id = dc.device_id
                    AND dc.associated_at <= d.event_datetime
                    AND (dc.disassociated_at IS NULL OR dc.disassociated_at >= d.event_datetime)
            )
            OR
            EXISTS (
                SELECT 1
                FROM {{ref('shipment_device')}} AS sd
                WHERE
                    d.device_id = sd.device_id
            )
        )
        {%- if is_incremental() %}
        -- Filter to ingested since last incremental run.
        AND d.ingested_at >= (SELECT max(ingested_at) FROM {{ this }})
        -- Restrict to the last 3 months of partitions. This will ensure that data uploaded no more than
        -- 3 months after it is captured will be retained.
        AND d.year_month >= date_format((SELECT max(ingested_at) - interval '3' month FROM {{ this }}), 'yyyyMM')
        {%- else %}
        -- Filter out unrealistic dates.
        AND d.year_month >= '201801'
        {%- endif %}
)
SELECT
    year_month,
    pk,
    dd.device_id,
    `time` AS recorded_at_ms,
    event_datetime AS recorded_at,
    ingested_at,
    CASE `type`
        WHEN 0 THEN 'temperature reading'
        WHEN 1 THEN 'humidity reading'
        WHEN 2 THEN 'shock event summary'
        WHEN 3 THEN 'battery reading - v2'
        WHEN 4 THEN 'light reading'
        WHEN 5 THEN 'battery reading - v1'
        WHEN 6 THEN 'events'
        WHEN 7 THEN 'epoch update event'
        WHEN 8 THEN 'light event summary'
        WHEN 9 THEN 'gps reading'
        WHEN 10 THEN 'shipment reset request'
        WHEN 11 THEN 'shipment ended via switch'
        WHEN 12 THEN 'silent mode toggled'
        WHEN 13 THEN 'switch/temp failsafe activated'
        WHEN 14 THEN 'gps blackout ended'
        WHEN 15 THEN 'battery + temperature reading'
        WHEN 30 THEN 'gps metrics'
        WHEN 31 THEN 'system metrics'
        WHEN 34 THEN 'temperature + humidity + light reading'
        WHEN 35 THEN 'temperature + humidity reading'
        ELSE 'invalid_type'
    END AS record_type,
    `type` IN (0, 15, 34, 35) AS has_temperature,
    `type` IN (1, 34, 35) AS has_humidity,
    `type` IN (4, 34) AS has_light,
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
    upload_time,
    upload_time-(time/1000)::int AS upload_delay,
    temperature,
    humidity,
    lux,
    shock_avg_above_thresh,
    shock_peak_mag,
    shock_dur_above_thresh,
    shock_mag_thresh,
    battery AS battery_mv,
    switch_to_storage AS evt_mode_switch_to_storage,
    switch_to_shipment AS evt_mode_switch_to_shipment,
    button_pressed AS evt_button_pressed,
    storage_mode AS evt_device_mode_to_storage,
    shipment_mode AS evt_device_mode_to_shipment,
    prev_time AS epoch_update_previous_time,
    current_uptime AS epoch_update_current_uptime,
    previous_uptime AS epoch_update_previous_uptime,
    CASE light_event_type
        WHEN 0 THEN 'high'
        WHEN 1 THEN 'low'
        ELSE NULL
    END AS light_evt_threshold_crossed,
    light_event_time AS light_evt_timestamp,
    light_reading AS light_evt_reading,
    uptime AS sys_uptime,
    shipment_time AS sys_shipment_mode_time,
    voltage AS sys_battery_voltage,
    ble_count AS sys_ble_connection_count,
    ble_time AS sys_ble_connection_time,
    ble_advert_count AS ble_advert_count,
    temp_hum_readings AS sys_temp_hum_readings,
    light_readings AS sys_light_readings,
    shock_count AS sys_shock_count,
    shock_time AS sys_shock_time,
    shock_enabled_time AS sys_shock_enabled_time,
    led_time AS sys_led_on_time,
    flash_write_count AS sys_spi_flash_write_count,
    latitude AS gps_latitude,
    latitude, -- deprecated
    longitude AS gps_longitude,
    longitude, -- deprecated
    elevation AS gps_elevation,
    course AS gps_course,
    heading AS gps_heading,
    speed AS gps_speed,
    location_accuracy AS gps_location_accuracy,
    external_temperature AS gps_external_temperature,
    gps_timestamp,
    gps_time_accuracy_estimate,
    gps_fix_request AS gps_fix_request_flags,
    CASE gps_fix_type
        WHEN 0 THEN 'No Fix'
        WHEN 1 THEN 'Dead Reckoning'
        WHEN 2 THEN '2D'
        WHEN 3 THEN '3D'
        WHEN 4 THEN 'GNSS + Dead Reckoning'
        WHEN 5 THEN 'Time Only'
        WHEN 255 THEN 'Fix Started / Pending'
        ELSE NULL
    END AS gps_fix_type,
    CASE shipment_reset
        WHEN 0 THEN false
        WHEN 1 THEN true
        ELSE NULL
    END AS shipment_reset_succeeded,
    concat_ws(
        '-',
        decode(substr(shipment_reset_user, 1, 8), 'UTF-8'),
        decode(substr(shipment_reset_user, 9, 4), 'UTF-8'),
        decode(substr(shipment_reset_user, 13, 4), 'UTF-8'),
        decode(substr(shipment_reset_user, 17, 4), 'UTF-8'),
        decode(substr(shipment_reset_user, 21, 12), 'UTF-8')
    ) AS shipment_reset_user_id,
    shipment_switch AS shipment_ended_via_switch,
    decode(tag, 'UTF-8') AS tag,
    CASE
        WHEN time_in_silent_mode IS NULL THEN NULL
        {#
            This appears to be the sentinel value used to designate that a device entered silent mode.
            The documented sentinel value is 0xFFFFFF, or -1 when interpreted as a signed 32-bit integer,
            However, the Go code that does the decoding converts seconds to milliseconds, so this sentinel
            becomes (-1)*1000 = -1000.
        #}
        ELSE time_in_silent_mode = -1000
    END AS entered_silent_mode,
    CASE
        WHEN time_in_silent_mode IS NULL THEN NULL
        WHEN time_in_silent_mode = -100 THEN 0
        ELSE {{ true_bigint_from_unsigned_int('time_in_silent_mode') }}
    END AS time_in_silent_mode,
    case
        when decode(tag, 'UTF-8') = 'frigga' then 'frigga'
        else 'parsyl'
    end as vendor_name
FROM
    changed_rows as dd
    left outer join {{ ref('thirdparty_device') }} tp_profiles ON dd.device_id = tp_profiles.device_id
