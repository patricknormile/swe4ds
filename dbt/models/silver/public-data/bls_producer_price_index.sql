with farm as (
    select 
        {{ dbt_utils.surrogate_key(['t_series_sources.group_code', 't_series_sources.item_code']) }} as item_id
        ,t_series_sources.*
    from (
        select 
            __ingested_at 
            ,date(concat(`year`,'-', substring(period,2,2),'-01')) as `year_month`
            ,periodname as `period_name`
            ,coalesce(latest,'false') = 'true' as `is_latest`
            ,cast(`value` as double) as index_value
            ,footnotes.code[0] as data_code
            ,series_id 
            ,case 
                when substring(series_id, 4, 3) in ('ID5','PFF') 
                    then substring(series_id, 4, 3)
                else 
                    substring(series_id, 4, 2) 
            end as group_code
            ,case 
                when substring(series_id, 4, 3) in ('ID5','PFF') 
                    then substring(series_id, 7, 9999)
                else 
                    substring(series_id, 6, 9999) 
            end as item_code
        from (
            select 
                {{ dbt_utils.star(from=source('prod_bronze','bls_farm_products_ppi'), except=['__index_level_0__']) }} 
            from {{source('prod_bronze','bls_farm_products_ppi')}} 
            union 
            select * from {{source('prod_bronze','bls_final_demand_food_exports_ppi')}} 
            union
            select * from {{source('prod_bronze','bls_processed_products_ppi')}} 
        ) 
    ) t_series_sources    
)   ,
index_low as (
    select 
        series_id
        ,index_value as ref_index_value
        ,year_month as ref_index_normalize_year_month
    from (
        select
            series_id
            ,index_value
            ,year_month
            ,row_number() over(partition by series_id order by year_month asc) as rn
        from farm
    ) farm_limit
    where farm_limit.rn = 1
)
select 
    {{ dbt_utils.surrogate_key(['farm.year_month', 'farm.series_id']) }} as series_key
    ,farm.* 
    ,grp.group_name
    ,item.item_name
    {%- for i in [1,2,4,6,8] %}
    ,item.item_code_{{i}}
    ,item.item_name_level_{{i}}
    {%- endfor %}
    ,case 
        when
            item.item_code_8 is not null
        then
            8
        when 
            item.item_code_6 is not null
        then
            6
        when 
            item.item_code_4 is not null
        then
            4
        when 
            item.item_code_2 is not null
        then
            2
        when
            item.item_code_1 is not null
        then
            1
    end as hierarchy_level
    ,index_low.ref_index_normalize_year_month
    ,index_low.ref_index_value
    ,round((farm.index_value / index_low.ref_index_value) * 100, 2) as adjusted_index_value
from farm
inner join index_low
    on farm.series_id = index_low.series_id
left join {{source('prod_bronze','bls_group_mapping')}} grp
    on farm.group_code = grp.group_code
left join {{ref('bls_item_hierarchy')}} item
    on farm.item_id = item.id 
order by series_id, `year_month` desc