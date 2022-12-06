with source as (

    select * from {{ source('databricks_query_history', 'query_history') }}

),

renamed as (

    select
        query_id as id,
        case when `status` = '' then null else `status` end as query_status,
        case when statement_type = '' then null else statement_type end as statement_type,
        case when plans_state = '' then null else plans_state end as plans_state,
        warehouse_id,
        query_text,
        spark_ui_url,

        user_id,
        user_name,

        executed_as_user_id,
        executed_as_user_name,

        dbsql_version::string as dbsql_version,
        case when channel_name = '' then null else channel_name end as channel_name,

        {# Query Stats #}
        query_start_time_ms,
        query_end_time_ms,
        duration,
        network_sent_bytes,
        read_remote_bytes,
        read_files_count,
        photon_total_time_ms,
        compilation_time_ms,
        execution_time_ms,
        rows_produced,
        task_total_time_ms,
        rows_read_count,
        rows_produced_count,
        total_time_ms,
        result_fetch_time_ms,
        write_remote_bytes,
        spill_to_disk_bytes,
        result_from_cache,
        read_cache_bytes,
        pruned_files_count,
        read_bytes,
        pruned_bytes,
        query_compilation_start_timestamp,
        execution_end_time_ms,
        read_partitions_count,

        {# Looker columns #}
        (looker_context_json : user_id) as looker_user_id,
        (looker_context_json : history_slug) as looker_history_slug,
        (looker_context_json : instance_slug) as looker_instance_slug,

        {# Fivetran columns (for incremental sync) #}
        _fivetran_batch,

        {# Partitioning #}
        date_format(_fivetran_synced, 'yyyyMM') as year_month
    from source
    inner join lateral (
        select
            btrim(regexp_extract(query_text, '-- Looker Query Context\s*(.*)\n'), " '") as looker_context_json
    ) as common
    where
        is_final
        {% if is_incremental() %}
        and _fivetran_batch > (select max(_fivetran_batch) from {{ this }})
        {% endif %}
)

select * from renamed


