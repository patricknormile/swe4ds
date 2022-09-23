
{{
    config(
        materialized=('table' if target.name == 'prod' else 'view')
    )
}}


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
    case when `zip`='90210' and state != 'CA' then null else `zip` end as `zip`,
    case when name like "%CC:%" then
        trim(split(split(name,"CC:")[1], "[)]")[0])
				else null
				end as `cost_center`
    from {{ source('prod_bronze', 'lineage_facility') }}