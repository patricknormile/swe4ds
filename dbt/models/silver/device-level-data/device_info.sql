select {{dbt_utils.star(
    from = source('prod_bronze', 'device_info__history'),
    except = ["__as_of", "__until"]
)}},
  1 as one
from {{ source('prod_bronze', 'device_info__history') }}
where __until is null
