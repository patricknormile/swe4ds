{% docs table_databricks %}
This table contains Databricks usage information and is managed by the
Databricks [billable usage
delivery](https://docs.databricks.com/administration-guide/account-settings/billable-usage-delivery.html)
feature. Databricks writes updated usage logs to S3 objects under
`s3://parsyl-data-billing-logs/databricks/billable-usage/csv/` on a daily basis.
{% enddocs %}

{% docs table_aws %}
This table is derived from an [AWS Cost and Usage
Report](https://aws.amazon.com/aws-cost-management/aws-cost-and-usage-reporting/)
in both the dev and production accounts that provide hour-level usage
aggregations across AWS. The "Consolidate AWS Usage Data" notebook, which runs nightly,
<!-- TODO: Add link --> rewrites the latest month's partition with the most recent data from both production and dev accounts.
{% enddocs %}
