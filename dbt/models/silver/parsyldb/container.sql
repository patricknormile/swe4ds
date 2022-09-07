{{
    config(
        materialized=('incremental' if target.name == 'prod' else 'view'),
        unique_key='id'
    )
}}
with has_temp_boolean as (
    select
        cnt.*,
        dd.has_temperature
    from {{ref('container_filtered')}} cnt
    join {{ref('device_container')}} dc on cnt.id = dc.container_id
    left join {{ref('device_data')}} dd on dc.device_id = dd.device_id
),
count_booleans as (
    select
        `description`,
        `name`,
        `created_at`,
        `updated_at`,
        `company_id`,
        `group_id`,
        `id`,
        `type`,
        `type_normalized`,
        `serial`,
        `power_source`,
        `make`,
        `model`,
        `container_commodity`,
        `container_location`,
        `goods_category`,
        `country_state`,
        `monitoring_time_months`,
        `monitoring_time_weeks`,
        `monitoring_time_days`,
        case
            when has_temperature is true then 1
            else 0
        end temp_check
    from
        has_temp_boolean
),
summed_counts as (
select
    `description`,
    `name`,
    `created_at`,
    `updated_at`,
    `company_id`,
    `group_id`,
    `id`,
    `type`,
    `type_normalized`,
    `serial`,
    `power_source`,
    `make`,
    `model`,
    `container_commodity`,
    `container_location`,
    `goods_category`,
    `country_state`,
    `monitoring_time_months`,
    `monitoring_time_weeks`,
    `monitoring_time_days`,
    sum(temp_check) has_data
from
    count_booleans
group by
    `id`,
    `description`,
    `name`,
    `created_at`,
    `updated_at`,
    `company_id`,
    `group_id`,
    `type`,
    `type_normalized`,
    `serial`,
    `power_source`,
    `make`,
    `model`,
    `container_commodity`,
    `container_location`,
    `goods_category`,
    `country_state`,
    `monitoring_time_months`,
    `monitoring_time_weeks`,
    `monitoring_time_days`
    )

select
    `description`,
    `name`,
    `created_at`,
    `updated_at`,
    `company_id`,
    `group_id`,
    `id`,
    `type`,
    `type_normalized`,
    `serial`,
    `power_source`,
    `make`,
    `model`,
    `container_commodity`,
    `container_location`,
    `goods_category`,
    `country_state`,
    `monitoring_time_months`,
    `monitoring_time_weeks`,
    `monitoring_time_days`,
    case
        when has_data >= 1 then true
        else false
    end has_data
from
    summed_counts


