{% test compare_to(model, column_name, operator, value) %}

with validation as (
    select
        {{ column_name }} as op_field
    from
        {{ model }}
),
validation_errors as (
    select
        op_field
    from
        validation
    where not (op_field {{ operator }} {{ value }})
)

select * from validation_errors

{% endtest %}
