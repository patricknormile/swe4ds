{%
    set nullable_columns = [
        'bootloader_esp',
        'bootloader_nordic',
        'cell_apn',
        'cell_carrier',
        'cell_firmware_version',
        'cell_operator',
        'cell_sim',
        'firmware_version_esp',
        'firmware_version_nordic',
        'hardware_version',
        'location_accuracy',
        'location_latitude',
        'location_longitude',
        'last_gps_reading_at'
    ]
%}

with source as (
    select *
    from {{ ref('device_shadow') }}
    {% if is_incremental() %}
        where
            (
                year > (select max(year) from {{ this }})
            )
            or
            (
                year = (select max(year) from {{ this }})
                and month >= (select max(month) from {{ this }})
            )
    {% endif %}
),

latest_attributes as (
    select
        {# Non-nullable colums - we can take the value from the most recent row #}
        device_id,
        ingested_at,
        year,
        month,
        {#/*
            Nullable colums - we must take the value from the most recent non-null row.
            We originally tried the following SQL:
            ```
            first_value(col, true) over (
                partition by device_id
                order by ingested at desc
                rows between current row and unbounded following
            )
            ```

            However, the implicit row frame is "between unbounded preceding and current row",
            and Databricks does not support changing to another row frame. The result was that
            `first_value` returned null until the row where the first non-null value was
            encountered. Using a separate window frame that orders the non-null values
            before any of the null values is overkill, but it it yields correct results.
        */#}
        {%- for col in nullable_columns %}
        first_value({{ col }}, true) over (partition by device_id order by case when {{ col }} is not null then ingested_at::int else 0 end desc) as {{ col }},
        {%- endfor %}
        row_number() over (partition by device_id order by ingested_at desc) as row_num
    from
        source
),

latest_record as (
    select
        * except (row_num)
    from
        latest_attributes
    where
        row_num = 1
),

renamed as (
    select
        {{ dbt_utils.surrogate_key([ 'device_id' ]) }} as id,
        * except(ingested_at),
        ingested_at as updated_at
    from latest_record
),

{#/*
    We cannot simply select from "renamed" because it is only going to
    contain data from the most recent partition(s), and it could lead
    to overwriting non-null values with null values. Instead, we have
    to join it with the existing rows that might match and accept the
    old value in the case that the new one is null.
*/#}
merged as (
    {%- if is_incremental() %}
    select
        t_new.id,
        t_new.device_id,
        {%- for col in nullable_columns %}
        case
            when t_new.`{{ col }}` is not null then t_new.`{{ col }}`
            else t_old.`{{ col }}`
        end as `{{ col }}`,
        {%- endfor %}
        t_new.updated_at,
        t_new.year,
        t_new.month
    from
        renamed as t_new
        left outer join {{ this }} as t_old using (id)
    {%- else %}
    select * from renamed
    {%- endif %}
)

select * from merged
