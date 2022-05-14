{{
    config(
        materialized=('incremental' if target.name == 'prod' else 'view'),
        partition_by=['year_month'],
        unique_key='id'
    )
}}
with base as (
select
    dd.device_id,
    dd.year_month,
    dd.recorded_at::date as `date`,
    dd.profile_id
from
    {{ref('device_data')}} dd
{%- if is_incremental() %}
where
    recorded_at >= (select max(`date`) - interval '5' day from {{ this }})
    and year_month >= date_format((select max(`date`) - interval '5' day from {{ this }}), 'yyyyMM')
{%- endif %}
group by
    `date`,
    dd.year_month,
    dd.device_id,
    dd.profile_id
)
select
b.*,
p.profile_type,
dc.container_id,
sd.shipment_id,
xxhash64(b.device_id, b.`date`, b.profile_id, dc.container_id, sd.shipment_id) as id
from base b
left join {{ref('device_container')}} dc on dc.device_id = b.device_id
join {{ref('product_profile')}} p on b.profile_id = p.id
left join {{ref('shipment_device')}} sd on b.device_id = sd.device_id

