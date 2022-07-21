with shipment_stakeholder_formatted as (
  select
    shipment_id,
    stakeholder_id company_id,
    'stakeholder' as relationship_type
  from
    {{ref('shipment_stakeholder')}}
),
shipment_owner as (
  select
    id shipment_id,
    company_id,
    'owner' as relationship_type
  from
   {{ref('shipment')}}
),
--now look for where company id in the shipment table matches a receiver id in the receiver_supplier table, and where they share a waypoint.
receiver as (
  select
    s.id as shipment_id,
    rs.receiver_id as company_id,
    'receiver' as relationship_type
  from
    {{ref('shipment')}} as s
    inner join {{ref('waypoint')}}  as w on s.destination_id = w.id
    inner join {{ref('receiver_supplier')}} as rs on s.company_id = rs.supplier_id
    and w.company_id = rs.receiver_id
),
--now look for where company id in the shipment table matches a supplier id in the receiver_supplier table, and where they share an origin.
supplier as (
  select
    s.id as shipment_id,
    rs.supplier_id as company_id,
    'supplier' as relationship_type
  from
    {{ref('shipment')}} as s
    inner join {{ref('waypoint')}} as w on s.origin_id = w.id
    inner join {{ref('receiver_supplier')}} as rs on s.company_id = rs.receiver_id
    and w.company_id = rs.supplier_id
),
--union all pieces.
final as (
  select
    *
  from
    supplier
  union
  select
    *
  from
    shipment_owner
  union
  select
    *
  from
    receiver
  union
  select
    *
  from
    shipment_stakeholder_formatted
)
select
  f.shipment_id,
  f.company_id,
  c.name company_name,
  f.relationship_type
from
  final f
  left join {{ref('company')}} c on f.company_id = c.id



