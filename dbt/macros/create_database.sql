{% macro create_database(name, owner = 'data-engineering', comment = 'Created via DBT create_database operation') %}
{% set sql_create %}
    create schema {{ name }} comment '{{ comment }}'
{% endset %}

{% set sql_owner %}
    alter schema {{ name }} owner to `{{ owner }}`
{% endset %}

{% set sql_grant %}
    grant all privileges on schema {{ name }} to `{{ owner }}`
{% endset %}

{% do run_query(sql_create) %}
{% do run_query(sql_owner) %}
{% do run_query(sql_grant) %}
{% do log("Database created", info=True) %}
{% endmacro %}
