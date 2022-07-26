select
s.*,
gh.corrected_stop_time gh_corrected_stop_time
from
{{source('prod_bronze', 'gh_shipments_real')}} gh
join {{ref('shipment')}} s on gh.id = s.id
where gh.valid is true

--all of shipment silver columns + corrected stop times 