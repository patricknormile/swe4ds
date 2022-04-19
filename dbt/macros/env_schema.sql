{% macro env_schema(suffix) -%}
    {{ target.schema + "_" + suffix }}
{%- endmacro %}
