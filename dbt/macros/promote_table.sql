{% macro promote_table(table, source_schema='prod_bronze', target_schema='prod_bronze') %}
{% set sql %}
    create table `parsyl`.`{{ target_schema }}`.`{{ table }}` as
    select * from `parsyl_dev`.`{{ source_schema }}`.`{{ table }}`
{% endset %}

{% do run_query(sql) %}
{% do log("Table promoted from `parsyl_dev`.`" ~ source_schema ~ "`.`" ~ table ~ "` to `parsyl`.`" ~ target_schema ~ "`.`" ~ table ~ "`.", info=True) %}
{% endmacro %}



