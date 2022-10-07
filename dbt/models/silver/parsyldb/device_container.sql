with final as (
    select
        d.id device_id,
        dc.container_id container_id,
        dc.associated_at,
        dc.disassociated_at
    from
        {{ source('prod_bronze', 'device_container__history') }} dc
        inner join {{ref('device_filtered')}} d on dc.device_id = d.device_id_long
    where
        dc.__until is null
)

select * from final
