{% macro test_offloaded_vs_cnt_devs(model, column_1, column_2) %}
    with validation as (
    select
        {{ column_1 }} offloaded_devices,
        {{ column_2 }} cnt_devs
    from
        {{ model }}),
    
    validation_errors as (
        select
            *
        from validation
        where offloaded_devices > cnt_devs
    )

    select *
    from validation_errors
{% endmacro %}