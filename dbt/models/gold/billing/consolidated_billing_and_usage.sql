WITH all_lines AS (
    SELECT
        timestamp AS `timestamp`,
        'Databricks' AS `vendor`,
        sku AS `service`,
        cluster AS `resource`,
        cluster_class `operation`,
        dbu_price_cents AS `unit_rate`,
        dbus AS `unit_quantity`
    FROM
        {{ ref("databricks") }}
    UNION ALL
    SELECT
        line_item_usage_end_date AS `timestamp`,
        'AWS' AS `vendor`,
        line_item_product_code AS `service`,
        line_item_resource_id AS `resource`,
        line_item_operation AS `operation`,
        COALESCE(
            CASE
                WHEN line_item_unblended_rate <> '' THEN line_item_unblended_rate::double
                ELSE NULL
            END,
            line_item_unblended_cost / line_item_usage_amount
        ) * 100 AS `unit_rate`, -- original is in terms of USD
        CASE
            pricing_term
            WHEN 'Reserved' THEN reservation_total_reserved_units
            WHEN 'OnDemand' THEN line_item_usage_amount
            WHEN 'Spot' THEN line_item_usage_amount
            ELSE 0
        END AS `unit_quantity`
    FROM
        {{ ref("aws") }}
)
SELECT
    *,
    unit_rate * unit_quantity AS `unit_cost`
FROM all_lines
