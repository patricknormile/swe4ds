select
    coalesce(d.cluster_name, '[SQL] ' || dse.name, d.cluster_id) as cluster,
    d.timestamp,
    d.dbus,
    d.machine_hours,
    d.cluster_node_type,
    s.sku,
    s.name as cluster_class,
    s.workload as `workload`,
    s.price::int as dbu_price_cents,
    s.price::int * d.dbus as cost_cents,
    s.serverless::boolean as is_serverless
from
    {{ source('prod_bronze_billing', 'databricks') }} as d
    left outer join {{ source('prod_bronze_billing', 'databricks_skus') }} as s on d.sku = s.sku
    left outer join {{ source('prod_bronze', 'databricks_sql_endpoint') }} as dse on d.cluster_id = dse.id
