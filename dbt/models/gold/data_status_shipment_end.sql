{#
This model matches shipment ids with devices that are associated
with those shipments, as well as whether they offloaded data to the
platform after the shipment start date and within 30 days of the
shipment end date. There may be multiple entries for each device and shipment
end date, but this is because the shipments only have one end date, but a
device may offload data multiple times before or within 30 days of that end date.
#}
{{
    config(
        materialized=('incremental' if target.name == 'prod' else 'view'),
        unique_key='shipment_id'
    )
}}
-- depends_on: {{ ref('device_data') }}
with min_device_data as (
    select
        {%- if is_incremental() %}
        (
            {#
                Get the minimum start time for any shipment with device data that may have changed since the
                last incremental run. Since we can have late data, we are conservative here and allow data to
                be up to 5 days late. This ensures that in each incremental run, we select all of the data for
                all of the shipments that may have been updated since the last run.
            #}
            select
                min(s.start_date_time)
            from
                {{ ref('shipment') }} s
                inner join {{ ref('shipment_device') }} sd on s.id = sd.shipment_id
                inner join {{ ref('device_data') }} d on sd.device_id = d.device_id
            where
                d.recorded_at >= (select max(last_activity_at) - interval '5' day from {{ this }})
                and d.year_month >= date_format((select max(last_activity_at) - interval '5' day from {{ this }}), 'yyyyMM') -- partition predicate
                and d.recorded_at between s.start_date_time and (s.end_date_time + interval '30' day)
        )
        {%- else %}
        to_timestamp(0)
        {%- endif %} as oldest_start_timestamp
),
data_offload as (
    select
        s.id shipment_id,
        dsd.device_id,
        dsd.data_offload,
        s.end_date_time ship_end_date,
        dsd.`date` as read_at
    from
        {{ ref('data_status_device_date') }} dsd
        join {{ ref('shipment_device') }} sd on dsd.device_id = sd.device_id
        join {{ ref('shipment') }} s on sd.shipment_id = s.id
    where
        dsd.`date` between s.start_date_time and (s.end_date_time + interval '30' day)
        and dsd.year_month >= date_format((select oldest_start_timestamp from min_device_data), "yyyyMM") -- partition predicate
        and s.end_date_time > s.start_date_time
),
shipments_offloaded_devices as (
    select
        count(distinct device_id) offloaded_devices,
        shipment_id,
        max(read_at) as last_activity_at
    from
        data_offload
    where
        data_offload = 1
    group by
        shipment_id
),
shipment_device_count as (
  select
    count(distinct device_id) ship_devs,
    shipment_id
  from
    {{ ref('shipment_device') }}
  group by
    shipment_id
)

select
    so.shipment_id,
    sd.ship_devs,
    so.offloaded_devices,
    so.last_activity_at
from
    shipments_offloaded_devices so
    join shipment_device_count sd on so.shipment_id = sd.shipment_id
