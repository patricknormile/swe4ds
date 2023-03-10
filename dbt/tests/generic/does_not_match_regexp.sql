{% test does_not_match_regexp(model, column_name, regexp) %}

    select *
    from {{ model }}
    where {{ column_name }} rlike '{{ regexp }}'

{% endtest %}
