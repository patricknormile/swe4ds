with with_time_boundary as (
    select
        {{ dbt_utils.surrogate_key(['device_id', 'profile_id']) }} as id,
        device_id,
        profile_id,
        min(recorded_at) as first_used_at,
        max(recorded_at) as last_used_at
    from
        {{ ref('device_data') }}
    where
        profile_id is not null
        {% if is_incremental() %}
        and ingested_at >= (select max(last_used_at) from {{ this }})
        and year_month >= date_format((select max(last_used_at) - interval '60' day from {{ this }}), 'yyyyMM')
        {% endif %}
    group by device_id, profile_id
)
select
    id,
    device_id,
    profile_id,
    first_used_at,
    last_used_at
from
    with_time_boundary
