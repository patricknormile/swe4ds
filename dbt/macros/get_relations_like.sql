{% macro get_relations_like(database, table_pattern) %}
    {%- call statement('get_tables', fetch_result=True) %}

        show tables in {{ database }} like '{{ table_pattern }}';

    {%- endcall -%}

    {%- set table_list = load_result('get_tables') -%}
    {%- set tbl_relations = [] -%}

    {%- for row in table_list['table'] -%}
        {%- set tbl_relation = api.Relation.create(
            schema=row.database,
            identifier=row.tableName,
            type="table"
        ) -%}
        {%- do tbl_relations.append(tbl_relation) -%}
    {%- endfor -%}


    {{ return(tbl_relations) }}
{% endmacro %}
