{% test cardinality_one(model, column_name) %}

    with validation as (
        select 
            count(distinct {{ column_name }}) as count_reference_field
        from 
            {{ model }}
        having count(distinct {{ column_name }}) > 1
    )
    select * from validation

{% endtest %}