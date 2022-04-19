/*this table joins containers and the storage groups table and flattens the relationships between containers and groups so you can see
the whole hierarchy at once. */
with group1 as 
    (select
        cnt.company_id,
        cnt.id container_id,
        cnt.created_at,
        cnt.name container_name,
        cnt.type_normalized container_type,
        cnt.description container_description,
        cnt.group_id group1_id,
        g.name group1_name,
        g.type group1_type,
        g.description group1_description,
        g.parent_id group2_id  
    from
        {{ref('storage_locations_group_expanded')}} g
        left join {{ref('container')}} cnt on g.id = cnt.group_id),
group2 as (
    select
        gr.company_id,
        gr.container_id,
        gr.created_at,
        gr.container_name,
        gr.container_type,
        gr.container_description,
        gr.group1_id,
        gr.group1_name,
        gr.group1_type,
        gr.group1_description,
        gr.group2_id,
        g.name group2_name,
        g.type group2_type,
        g.description group2_description,
        g.parent_id group3_id
    from
        group1 gr
       left join {{ref('storage_locations_group_expanded')}} g on gr.group2_id = g.id
)
select
    gr.company_id,
    gr.container_id,
    gr.created_at,
    gr.container_type,
    gr.container_name,
    gr.container_description,
    gr.group1_id,
    gr.group1_name,
    gr.group1_type,
    gr.group1_description,
    gr.group2_id,
    gr.group2_name,
    gr.group2_type,
    gr.group2_description,
    gr.group3_id,
    g.name group3_name,
    g.type group3_type,
    g.description group3_description
from
    group2 gr
    left join {{ref('storage_locations_group_expanded')}} g on gr.group3_id = g.id

