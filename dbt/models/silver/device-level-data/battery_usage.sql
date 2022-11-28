select
  device_id,
  recorded_at,
  ingested_at,
  sys_battery_voltage,
  case record_type
    when 'system metrics' then coalesce(
      (sys_uptime - sys_shipment_mode_time) / sec_scalar * storage_mode_ma,
      0.0
    ) + coalesce(
      sys_shipment_mode_time / sec_scalar * shipment_mode_ma,
      0.0
    ) + coalesce(
      sys_ble_connection_time / ms_scalar * ble_connection_ma,
      0.0
    ) + coalesce(
      ble_advert_count * (ble_adv_ms / ms_scalar) * ble_adv_ma,
      0.0
    ) + coalesce(
      sys_temp_hum_readings * (temp_ms / ms_scalar) * temp_ma,
      0.0
    ) + coalesce(
      sys_light_readings * (light_ms / ms_scalar) * light_ma,
      0.0
    ) + coalesce(
      sys_led_on_time * (led_ma / ms_scalar), 0.0
    ) + coalesce(
      sys_spi_flash_write_count * (flash_ms / ms_scalar) * flash_ma,
      0.0
    ) + (
      case
        when sys_shock_enabled_time is not null
        and sys_shock_enabled_time > sys_shipment_mode_time then ((sys_shock_time / ms_scalar) * shock_evt_ma) + (
          (sys_shock_enabled_time / sec_scalar) * shock_base_ma
        )
        else 0.0
      end
    )
  end as battery_used
from
  {{ ref('device_data') }}
  inner join lateral (
    select
      3600.0 as sec_scalar,
      3600000.0 as ms_scalar,
      0.006 as storage_mode_ma,
      0.008 as shipment_mode_ma,
      3.0 as ble_connection_ma,
      3.36 as ble_adv_ms,
      3.75 as ble_adv_ma,
      15.0 as temp_ms,
      5.0 as temp_ma,
      5.0 as light_ms,
      5.0 as light_ma,
      30.0 as led_ma,
      150.0 as flash_ms,
      9.0 as flash_ma,
      5.0 as shock_evt_ma,
      0.135 as shock_base_ma,
      -- currently unused:
      0.015 as gps_aux_pwr_base_ma,
      40.0 as gps_main_pwr_ma
  ) as c
where
  record_type = 'system metrics'
  {%- if is_incremental() %}
    and ingested_at > (select max(ingested_at) from {{ this }})
    and year_month >= date_format((select max(`ingested_at`) - interval '60' day from {{ this }}), 'yyyyMM')
  {%- endif %}
