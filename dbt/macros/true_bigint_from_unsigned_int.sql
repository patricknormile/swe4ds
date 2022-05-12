{% macro true_bigint_from_unsigned_int(column_name) %}
conv(substr(conv({{ column_name }}::string, 10, 16) from 9 for 8), 16, 10)
{% endmacro %}
