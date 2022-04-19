{% macro test_is_not_carrier(model, column_name) %}

    select
        {{ column_name }}
    from
        {{ model }}
    where
        {{ column_name }} = 'carrier'

{% endmacro %}