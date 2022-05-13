{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- set suffix='_default' -%}
    {%- if env_var('DBT_OVERRIDE_SCHEMA', 'unset') != 'unset' -%}
        {{ env_var('DBT_OVERRIDE_SCHEMA') }}
    {%- elif custom_schema_name is not none -%}
        {%- set suffix -%}
            _{{ custom_schema_name | trim }}
        {%- endset -%}
        {{ target.schema }}{{ suffix }}
    {%- endif -%}
{%- endmacro %}
