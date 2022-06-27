{{
    config(
        materialized=('incremental' if target.name == 'prod' else 'view'),
        partition_by=['year_month'],
        unique_key='id'
    )
}}
with device_check_inner as (
    select
        device_id,
        recorded_at::date as `date`,
        year_month,
        temperature,
        case
            when temperature is null then 0
        else 1
        end as data_offload_cnt
    from
        {{ ref('device_data') }}
    {%- if is_incremental() %}
    where
        recorded_at >= (select max(`date`) - interval '5' day from {{ this }})
        and year_month >= date_format((select max(`date`) - interval '5' day from {{ this }}), 'yyyyMM')
    {%- endif %}
)

select
    xxhash64(device_id, `date`) as id,
    device_id,
    `date`,
    year_month,
    max(temperature) temperature,
    max(data_offload_cnt) data_offload
from
    device_check_inner
group by
    device_id,
    `date`,
    year_month
order by
    device_id,  `date`
