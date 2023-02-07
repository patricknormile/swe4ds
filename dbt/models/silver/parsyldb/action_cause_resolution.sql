-- join action to action_action_cause and then both to the action_cause table to get the actual context info and explode action/cause/resolution info.
select
    a.id,
    a.company_id,
    a.container_id,
    a.user_id,
    a.created_at,
    a.updated_at,
    aac.action_cause_id,
    ac.cause:['en-US']::string cause_description,
    aar.action_resolution_id,
    ar.resolution:['en-US']::string resolution_description

from
    {{ref('action')}} a
join
    {{ref('action__action_cause')}} aac on a.id = aac.action_id
join
    {{ref('action__action_resolution')}} aar on a.id = aar.action_id
join
    {{ref('action_cause')}} ac on aac.action_cause_id = ac.id
join
    {{ref('action_resolution')}} ar on aar.action_resolution_id = ar.id
