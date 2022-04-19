{% macro test_is_carrier(model, column_name) %}
    with validation as (
    select
        {{ column_name }} type_field
    from
        {{ model }}),
    
    validation_errors as (
        select
            type_field
        from validation
        where type_field != 'carrier'
    )

    select *
    from validation_errors
{% endmacro %}
