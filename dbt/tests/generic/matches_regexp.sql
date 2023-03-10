{% test matches_regexp(model, column_name, regexp) %}

    select *
    from {{ model }}
    where {{ column_name }} not rlike '{{ regexp }}'

{% endtest %}
