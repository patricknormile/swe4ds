{% macro test_device_id_med_length(model, column_name) %}
    with validation as (
    select
        {{ column_name }} device_id
    from
        {{ model }}),
    
    validation_errors as (
        select
            device_id
        from validation
        where length(device_id) > 8
    )

    select *
    from validation_errors
{% endmacro %}