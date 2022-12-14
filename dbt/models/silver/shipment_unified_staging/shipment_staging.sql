
select
    s.*,
    {{ dbt_utils.surrogate_key(['s.id', 'data_source'])}} row_id,
    c.market 
from
    {{ ref('shipment') }} s
join {{ ref('company') }} c on s.company_id = c.id