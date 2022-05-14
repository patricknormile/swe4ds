{% macro list_databases(like=None) %}
{% set sql %}
    show schemas{% if like is not none %} like '{{ like }}'{% endif %}
{% endset %}

{% set results = run_query(sql) %}
{% for row in results.rows %}
    {% do log(row[0], info=True) %}
{% endfor %}

{% endmacro %}
