{% macro drop_database(name, cascade=False) %}
{% set sql %}
    drop schema {{ name }}{% if cascade %} cascade{% endif %}
{% endset %}

{% do run_query(sql) %}
{% do log("Database dropped", info=True) %}
{% endmacro %}
