{% macro try_parse_us_date(column_name) %}
case
  when
    regexp_like({{ column_name }}, '\\d{1,2}/\\d{1,2}/\\d{4}')
    and regexp_extract(
        {{ column_name }},
        '(\\d{1,2})/\\d{1,2}/\\d{4}',
        1
    )::int between 1 and 12
    and regexp_extract(
        {{ column_name }},
        '\\d{1,2}/(\\d{1,2})/\\d{4}',
        1
    )::int between 1 and 31
    and regexp_extract(
        {{ column_name }},
        '\\d{1,2}/\\d{1,2}/(\\d{4})',
        1
    )::int between 1 and 31
  then to_date({{ column_name }}, 'M/d/yyyy')
end
{% endmacro %}
