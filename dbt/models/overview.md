{% docs __overview__ %}
# Parsyl DBT Overview

This repository contains all of the DBT transformations, configuration, and
supporing tooling to manage Parsyl's SQL-oriented pipelines.

## Directory Structure

Below is a skeleton of the directory structure that the repository follows:

```
├── analyses
├── data
├── macros
├── models
│   ├── bronze
│   |   ├── docs.md
│   │   └── schema.yml
│   ├── gold
│   |   ├── docs.md
│   |   ├── my_gold_model.sql
│   │   └── schema.yml
│   └── silver
│       ├── sub-project
│       │   ├── docs.md
│       │   ├── schema.yml
│       │   └── some_model.sql
│       ├── docs.md
│       ├── my_silver_model.sql
│       └── schema.yml
├── scripts
├── seeds
│   ├── my_project
│   |   └── another_table.csv
│   └── some_table.csv
├── tests
├── dbt_project.yml
├── profiles.yml
└── requirements.txt
```

At a high level, this repo follows the common dbt project structure, but we add
an additional level of organization to the models directory.

Under the `models` directory, we organize models under their lifecycle
classification:

- `bronze`: Raw data that has been ingested. This may come from an automated
  process such as change data capture or be manual uploads. Since these tables
  are not modeled by definition, this directory only contains a [dbt
  properties](https://docs.getdbt.com/reference/configs-and-properties) file and
  documentation. Tables declared in this directory live within a `prod_bronze`
  database. We do not current have databases for non-production bronze tables.
  Instead, we recommend working with intermediate or temporary data in the
  `default` database and moving it to `prod_bronze` when it is ready to be used
  in production.
- `silver`: Filtered and transformed models that are derived from one or more
  bronze tables. Silver tables are typically rendered as views, but if there is
  intensive processing that must be performed, they may be materialized as
  tables. If materialized, we should prever incremental materialization wherever
  possible. Tables declared in this directory live within an `<env>_silver`
  database.
- `gold`: Aggregated models containing business metrics and heavily processed
  data suitable for reports. Gold tables are often materialized as tables since
  they typically power dashboards and low-latency explorations. Tables declared
  in this directory live within an `<env>_gold` database.

Both `silver` and `gold` directories may contain an additional level of
organization that can be used to segregate models associated with some
particular project. This level of structure is typically not reflected in the
database, so models will end up in the `<env>_<lifecycle>` database by default.
However, it is acceptable to configure a separate database using the convention
`<env>_<lifecycle>_<project>` if that helps with organization or if there would
be naming conflicts otherwise.

The `generate_schema_name` macro is called by dbt to determine the appropriate
database for any model or reference. This macro, along with the model
configuration in `dbt_project.yml` is what enforces the database naming conventions.

Several additional files and folders should be noted:

| Location           | Description                                                                                                                                                               |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `scripts`          | Bash and python scripts for common tasks and automation. Each script should contain a comment at or near the top of the file with a description of its purpose and usage. |
| `scripts/lib`      | Common code that is shared between Python scripts.                                                                                                                        |
| `profiles.yml`     | DBT profiles file used in CI. This is not typically used locally.                                                                                                         |
| `requirements.txt` | Requirements file for the packages that should be installed into the Python virtualenv.                                                                                   |

## Best Practices

- When creating a new model, please add an entry to the `schema.yml` file in the
directory in which the model resides. If you are adding a new model directory,
please create a `schema.yml` file alongside your new model(s). The schema should
contain at least a name and data type for every column in the model. Each column
should typically have a description as well.
  - Document if a column is calculated or passed through from an upstream
    table/model.
  - Silver models should document any filtering that they perform in the
    model-level description.

## Conventions

The following sections describe some conventions that are used across multiple
models.

### Link Tables

When defining a silver version of a link table, we should perform an inner join
on the silver versions of the linked tables so that the link table excludes
entries that correspond to records that have been filtered out. By doing this,
we can rely on the fact that other mod For example, we should prefer this:

```sql
select
  foo.id as foo_id
  bar.id as bar_id
from
  foo_bar
  inner join {{'{{'}} ref('foo') }} as foo on foo_bar.foo_id = foo.id
  inner join {{'{{'}} ref('bar') }} as bar on foo_bar.bar_id = bar.id
-- where ...
```

over this:

```sql
select
  fb.foo_id
  fb.bar_id
from
  foo_bar as fb
-- where ...
```

### Device ID

All tables that reference a device id (except for the device
table) will have the medium length device id associated with the table, named
`device_id`. `device_id_long` will be the longest device id, and `device_id_short`
will be the shortest device id, formerly referred to as `nice_id`.
`device_id_med` is an alias for `id`.

### Dates and Times

`_at` as a column name or suffix will always indicate a `TIMESTAMP` column, and
`date` as a column name will always indicate a `DATE` type. Since we are using
Looker, not all tables need a `date` column, since it can be calculated from
`_at`. Note that some tables use a timestamp column called `date_time`, but we
are moving away from this pattern in favor of a more standard naming scheme.

{% enddocs %}
