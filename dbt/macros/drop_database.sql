{% macro drop_database(name, cascade=False, if_exists=True) %}
{% set sql %}
    drop schema{% if if_exists %} if exists{% endif %} {{ name }}{% if cascade %} cascade{% endif %}
{% endset %}

{% do run_query(sql) %}
{% do log("Database dropped", info=True) %}
{% endmacro %}
