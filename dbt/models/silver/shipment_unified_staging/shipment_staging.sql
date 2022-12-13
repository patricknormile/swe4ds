
select
    *,
    {{ dbt_utils.surrogate_key(['id', 'data_source'])}} row_id 
from
    {{ ref('shipment') }}