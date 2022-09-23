/*this table joins containers and the storage groups table and flattens the relationships between containers and groups so you can see
the whole hierarchy at once. */
with place1 as (
    select
        cnt.company_id,
        cnt.id as container_id,
        cnt.created_at,
        cnt.name as container_name,
        cnt.type_normalized as container_type,
        cnt.description as container_description,
        cnt.place_id as place1_id,
        p.name as place1_name,
        p.type as place1_type,
        p.description as place1_description,
        p.shipping_origin,
        p.shipping_destination,
        p.location_id,
        p.parent_id as place2_id
    from
        {{ref('place')}} p
        left join {{ref('container')}} cnt on p.id = cnt.place_id
), place2 as (
    select
        p1.company_id,
        p1.container_id,
        p1.created_at,
        p1.container_name,
        p1.container_type,
        p1.container_description,
        p1.place1_id,
        p1.place1_name,
        p1.place1_type,
        p1.place1_description,
        p1.shipping_origin,
        p1.shipping_destination,
        p1.location_id,
        p1.place2_id,
        p.name as place2_name,
        p.type as place2_type,
        p.description as place2_description,
        p.parent_id as place3_id
    from
        place1 p1
        left join {{ref('place')}} p on p1.place2_id = p.id
)
select
    p2.company_id,
    p2.container_id,
    p2.created_at,
    p2.container_type,
    p2.container_name,
    p2.container_description,
    p2.place1_id,
    p2.place1_name,
    p2.place1_type,
    p2.place1_description,
    p2.shipping_origin,
    p2.shipping_destination,
    p2.location_id,
    p2.place2_id,
    p2.place2_name,
    p2.place2_type,
    p2.place2_description,
    p2.place3_id,
    p.name place3_name,
    p.type place3_type,
    p.description place3_description
from
    place2 p2
    left join {{ref('place')}} p on p2.place3_id = p.id



