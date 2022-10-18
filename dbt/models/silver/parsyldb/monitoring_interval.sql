with with_timestamps as (
    select
        {{
            dbt_utils.star(
                from=source('prod_bronze', 'monitoring_interval__history'),
                except=[
                    "__as_of",
                    "__until",
                    "start",
                    "stop"
                ]
            )
        }},
        to_timestamp(`start` / 1000) started_at,
        case
            when `stop` > 0 then to_timestamp(`stop` / 1000)
        end as stopped_at
    from
        {{ source('prod_bronze', 'monitoring_interval__history') }}
    where
        __until is null
)
select
    *,
    case
        when stopped_at is not null then stopped_at - started_at
    end as duration
from
    with_timestamps
