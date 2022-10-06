with with_row_number as (
    select
        row_number() over (
            partition by device_id
            order by last_used_at desc
        ) as row_num,
        device_id,
        profile_id
    from
        {{ ref('device_profile_history') }}
), final as (
    select
        prev.device_id,
        prev.profile_id,
        pp.profile_type
    from
        with_row_number as prev
        inner join {{ ref('product_profile') }} as pp on prev.profile_id = pp.id
    where
        prev.row_num = 1
)

select * from final
