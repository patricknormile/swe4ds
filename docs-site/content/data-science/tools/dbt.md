---
title: "DBT"
date: 2022-04-18T21:52:34-06:00
---

We use DBT to document any tables that are generated as part of the data science
workflow, whether these are:

- Raw sources that we generate or ingest from a third party
- Transformed and/or filtered data sets/data models that are derived from raw
  sources.

We follow the same bronze/silver/gold lifecycle schema used by data analytics
and engineering. See [here](/data-analytics/dbt/) for details about
DBT project organization.

## Documenting Sources

If you have created a table in the `prod_bronze` database, it should be
documented as a dbt _source_. There is a script in `dbt/scripts/codegen-source`
that will get table information from an existing Databricks table and generate a
source documentation stub.

Once you have followed the appropriate steps to [run DBT
locally](/data-analytics/dbt/#running-locally), you can run this script as:

```sh
# From <repo>/dbt:
./scripts/codegen-source my_new_table
```

This will generate a documentation stub in `dbt/models/bronze/my_new_table.yml`.
Please update this file with column data types and descriptions as appropriate.
