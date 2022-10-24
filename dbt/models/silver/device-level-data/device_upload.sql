{% set device_upload_relations = get_relations_like('prod_bronze', 'device_upload_20*') %}
with source as (
    {% for relation in device_upload_relations -%}
        select * from {{ relation }}
        {% if not loop.last -%}
            union all
        {% endif -%}
    {%- endfor -%}
)
select
    {{dbt_utils.star(from=source('prod_bronze', 'device_upload__history'), except=["__as_of", "__until"])}},
    d.model gateway_model
from
    source du
    left join {{ref('device')}} d on du.gateway_id = d.id
where
    __until is null
