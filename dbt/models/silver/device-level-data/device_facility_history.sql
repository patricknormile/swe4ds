select
    {{
        dbt_utils.star(
            from = source('prod_bronze', 'device_facility_history__history'),
            except = ["__as_of", "__until", "group_id"]
        )
    }},
    group_id as place_id
from
    {{ source('prod_bronze', 'device_facility_history__history') }}
where
    __until is null


