with
temp_check as (
    select
        dc.container_id,
        any(dd.has_temperature) as has_data
    from
        {{ref('device_container_latest')}} dc
        inner join {{ref('device_data')}} dd on dc.device_id = dd.device_id
    group by container_id
)
,renamed as (
    select
        {{
            dbt_utils.star(from=ref('container_filtered'), relation_alias='cnt', except=["properties", "group_id"])
        }},
        cnt.group_id as place_id,
        coalesce(tc.has_data, false) as has_data,
        (cnt.properties : `type`)::string as `type`,
        lower((cnt.properties : `type`)::string) as type_normalized,
        (cnt.properties : `serial`)::string as `serial`,
        (cnt.properties : powerSource)::string as power_source,
        (cnt.properties : make)::string as make,
        (cnt.properties : model)::string as model,
        cl.container_commodity,
        cl.container_location,
        cl.goods_category,
        cl.country_state
    from
        {{ref('container_filtered')}} as cnt
        left outer join temp_check as tc on cnt.id = tc.container_id
        left outer join {{
            source('prod_bronze', 'container_commodity_location')
        }} as cl on cnt.id = cl.container_id
)
,make_model as (
    select
        r.* except(make, model)
        ,coalesce(mk.make, r.make) as make
        ,coalesce(md.model, r.model) as model
    from
        renamed as r
        left outer join {{ ref('make') }} as mk on r.make = mk.id
        left outer join {{ ref('model') }} as md on r.model = md.id
)

select * from make_model
