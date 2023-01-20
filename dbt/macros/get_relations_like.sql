{% macro get_relations_like(schema, table_pattern, catalog='parsyl') %}
    {%- call statement('get_tables', fetch_result=True) %}

        select
            table_name
        from
            system.information_schema.tables
        where
            table_catalog = '{{ catalog }}'
            and table_schema = '{{ schema }}'
            and table_name like '{{ table_pattern }}';

    {%- endcall -%}

    {%- set table_list = load_result('get_tables') -%}
    {%- set tbl_relations = [] -%}

    {%- for row in table_list['table'] -%}
        {%- set tbl_relation = api.Relation.create(
            database=catalog,
            schema=schema,
            identifier=row.table_name,
            type="table"
        ) -%}
        {%- do tbl_relations.append(tbl_relation) -%}
    {%- endfor -%}


    {{ return(tbl_relations) }}
{% endmacro %}
