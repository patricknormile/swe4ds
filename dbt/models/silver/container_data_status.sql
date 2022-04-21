/* This model matches container ids with devices that are associated
with those shipments, as well as whether they offloaded data to the
platform after the container was created. */
with data_offload as (
    select
        cnt.container_id,
        dsd.device_id,
        dsd.data_offload,
        dsd.`date`
    from
        {{ ref('data_status_device_date') }} dsd
        join {{ ref('device_container') }} dc on dsd.device_id = dc.device_id
        join {{ ref('container_group') }} cnt on dc.container_id = cnt.container_id
    where
        dsd.`date` >= cnt.created_at
),
containers_offloaded_devices as (
    select
        count(distinct device_id) offloaded_devices,
        container_id
    from
        data_offload
    where
        data_offload = 1
    group by
        container_id
),
container_device_count as (
  select
    count(distinct device_id) cnt_devs,
    container_id
  from
    {{ ref('device_container') }}
  group by
    container_id
)

select
    so.container_id,
    sd.cnt_devs,
    so.offloaded_devices
from
    containers_offloaded_devices so
join container_device_count sd on so.container_id = sd.container_id
