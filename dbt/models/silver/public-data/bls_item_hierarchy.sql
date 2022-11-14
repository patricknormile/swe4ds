with tbl as (
    select 
        group_code 
        ,item_code
        ,item_name
        ,length(item_code) as item_length
        ,substring(item_code,0,1) as item_code_1
        ,substring(item_code,0,2) as item_code_2
        ,substring(item_code,0,4) as item_code_4
        ,substring(item_code,0,6) as item_code_6
        ,substring(item_code,0,8) as item_code_8
        ,__ingested_at
    from {{source('prod_bronze','bls_item_mapping')}}
),
    {%- for i in [1,2,4,6,8] %}
      tbl_{{i}} as (
            select 
                group_code
                ,item_code_{{i}}
                ,item_name as item_name_level_{{i}}
            from tbl where item_length = {{ i }}
      ) {%- if not loop.last %} ,{% endif %}
  
  {%- endfor %}

select 
    {{ dbt_utils.surrogate_key(['tbl.group_code', 'tbl.item_code']) }} as id
    ,tbl.group_code
    ,tbl.item_code
    ,tbl.item_name
    {%- for i in [1,2,4,6,8] %}
    ,tbl_{{i}}.item_code_{{i}}
    ,tbl_{{i}}.item_name_level_{{i}}{%- endfor %}
    ,tbl.__ingested_at
from 
    tbl
{%- for i in [1,2,4,6,8] %}
left join 
    tbl_{{i}}
    on tbl.group_code = tbl_{{i}}.group_code
    and tbl.item_code_{{i}} = tbl_{{i}}.item_code_{{i}}
{%- endfor %}
    