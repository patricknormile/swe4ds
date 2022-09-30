select
    {{dbt_utils.star(from=source('prod_bronze', 'device_upload__history'), except=["__as_of", "__until"])}},
    d.model gateway_model
from
    {{ source('prod_bronze', 'device_upload__history') }} du
    left join {{ref('device')}} d on du.gateway_id = d.id
where
    __until is null
