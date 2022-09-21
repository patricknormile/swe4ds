
{{
    config(
        materialized=('table' if target.name == 'prod' else 'view'),
        unique_key='id'
    )
}}

with cleaned as (
    select
    `address`,
    `city`,
    case when `commodity`='NA' then null
    	when lower(`commodity`) = 'undefined' then null
    	else `commodity` end as `commodity`,
    `id`,
    `latitude`,
    `longitude`,
    `nSight2Active`,
    `nSightActive`,
    `name`,
    `slug`,
    `state`,
    `timezoneName`,
    case when `type`='NA' then null else `type` end as `type`,
    case when `wms`='NA' then null else `wms` end as `wms`,
    case when `zip`='90210' and state != 'CA' then null else `zip` end as `zip`
    from {{ source('prod_bronze', 'lineage_facility') }}
),
cost_center as (
    select
    `id`,
    case when name like "%CC: %" then
        split(split(name,"CC: ")[1], "[)]")[0]
	else null
	end as `cost_center`
	from cleaned
)

select
    `address`,
    `city`,
    `commodity`,
    cleaned.`id`,
    `latitude`,
    `longitude`,
    `nSight2Active`,
    `nSightActive`,
    `name`,
    `slug`,
    `state`,
    `timezoneName`,
    `type`,
    `wms`,
    `zip`,
    `cost_center`
    from cleaned
    left join cost_center
        on cleaned.id = cost_center.id