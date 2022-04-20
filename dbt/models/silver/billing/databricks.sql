SELECT
    coalesce(d.cluster_name, '[SQL] ' || dse.name, d.cluster_id) AS cluster,
    d.timestamp,
    d.dbus,
    d.machine_hours,
    d.cluster_node_type,
    d.sku,
    s.name AS cluster_class,
    s.workload AS `workload`,
    s.price AS dbu_price_cents,
    s.price * d.dbus AS cost_cents
FROM
    {{ source(env_schema('bronze_billing'), 'databricks') }} AS d
    INNER JOIN {{ ref('databricks_skus') }} AS s ON d.sku = s.sku
    LEFT OUTER JOIN {{ source(env_schema('bronze'), 'databricks_sql_endpoint') }} AS dse ON d.cluster_id = dse.id
