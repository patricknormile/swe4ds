{% set device_upload_relations = get_relations_like('prod_bronze', 'device_upload_20%') %}
with
source as (
    {% for relation in device_upload_relations if '_staged_' not in relation.identifier -%}
        select * from {{ relation }}
        {% if not loop.last -%}
            union all
        {% endif -%}
    {%- endfor -%}
)
,filtered as (
    select
        * except(__as_of, __until)
    from
        source
    where
        __until is null
        {% if is_incremental() %}
            and uploaded_at > (select max(uploaded_at) from {{ this }})
        {% endif %}
)
,augmented as (
    select
        {{ dbt_utils.surrogate_key(['du.device_id', 'du.uploaded_at']) }} as device_upload_id,
        du.*
        ,coalesce(h3_idx.locality_hk, 0) as locality_key
        ,d.model as gateway_model

        {# Partitioning #}
        ,date_format(uploaded_at, 'yyyyMM') as year_month
    from
        filtered as du
        left join {{ ref('device') }} as d on du.gateway_id = d.id
        left join {{ ref('location') }} as l on du.location_id = l.id
        left join {{ source('locality', 'idx_h3_r8') }} as h3_idx on h3_longlatash3(l.longitude, l.latitude, 8) = h3_idx.h3_cell_id
)

select * from augmented
