{% macro drop_databases_like(pattern, cascade=False) %}
    {% set sql %}
        show schemas like '{{ pattern }}'
    {% endset %}

    {% set results = run_query(sql) %}
    {% for row in results.rows %}
        {% do drop_database(row[0], cascade=cascade) %}
    {% endfor %}
{% endmacro %}
