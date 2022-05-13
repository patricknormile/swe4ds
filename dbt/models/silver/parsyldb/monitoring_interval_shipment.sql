select
    * except(__as_of, __until)
from
    {{ source('prod_bronze', 'monitoring_interval_shipment__history') }}
where
    __until is null
