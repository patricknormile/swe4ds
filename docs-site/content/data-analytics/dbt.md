---
title: "DBT"
date: 2022-08-04T08:56:28-06:00
---

Parsyl uses DBT as the primary tool for modeling data for the purposes of
analytics, reporting, and exploratory BI.

## Directory Structure

The [data-team repository](https://github.com/parsyl/data-team/tree/dev/dbt)
contains all of the DBT transformations, configuration, and supporting tooling
to manage Parsyl's SQL-oriented pipelines. Below is a skeleton of the directory
structure that the repository follows:

```
├── dbt
    ├── analyses
    ├── data
    ├── macros
    ├── models
    │   ├── bronze
    │   |   ├── docs.md
    │   |   ├── project_a_schema.yml
    │   │   └── schema.yml
    │   ├── gold
    │   |   ├── docs.md
    │   |   ├── my_gold_model.sql
    │   │   └── my_gold_model.yml
    │   └── silver
    │       ├── sub-project
    │       │   ├── docs.md
    │       │   ├── some_model.yml
    │       │   └── some_model.sql
    │       ├── docs.md
    │       ├── my_silver_model.sql
    │       └── my_silver_model.yml
    ├── scripts
    ├── tests
    ├── dbt_project.yml
    ├── packages.yml
    ├── profiles.yml
    └── requirements.txt
```

At a high level, this repo follows the common dbt project structure, but we add
an additional level of organization to the models directory.

Under the `models` directory, we organize models under their lifecycle
classification:

- `bronze`: Raw data that has been ingested. This may come from an automated
  process such as change data capture or be manual uploads. Since these tables
  are not modeled by definition, this directory only contains [dbt
  properties](https://docs.getdbt.com/reference/configs-and-properties) files
  and documentation. Tables declared in this directory live within an
  `<env>_bronze` database. Every silver table should select from at least one
  `prod_bronze` table. A separate properties file may be created for each table,
  or multiple related tables may be grouped together into a single file.
- `silver`: Filtered and transformed models that are derived from one or more
  bronze tables. Silver tables are typically rendered as views, but if there is
  intensive processing that must be performed, they may be materialized as
  tables. If materialized, we should prefer incremental materialization wherever
  possible. Tables declared in this directory live within an `<env>_silver`
  database.
- `gold`: Aggregated models containing business metrics and heavily processed
  data suitable for reports. Gold tables are often materialized as tables since
  they typically power high-level dashboards and low-latency explorations.
  Tables declared in this directory live within an `<env>_gold` database.

Both `silver` and `gold` directories may contain an additional level of
organization that can be used to segregate models associated with some
particular project. This level of structure is typically not reflected in the
database, so models will end up in the `<env>_<lifecycle>` database by default.
However, it is acceptable to configure a separate database using the convention
`<env>_<lifecycle>_<project>` if that helps with organization or if there would
be naming conflicts otherwise.

Several additional files and folders should be noted:

| Location           | Description                                                                                                                                                               |
| ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `scripts`          | Bash and python scripts for common tasks and automation. Each script should contain a comment at or near the top of the file with a description of its purpose and usage. |
| `scripts/lib`      | Common code that is shared between Python scripts.                                                                                                                        |
| `dbt_project.yml`  | DBT profiles file used in CI. This is not typically used locally.                                                                                                         |
| `profiles.yml`     | DBT profiles file used in CI. This is not typically used locally.                                                                                                         |
| `packages.yml`     | DBT package definitions. These will be installed locally and in CI.                                                                                                       |
| `requirements.txt` | Requirements file for the packages that should be installed into the Python virtualenv.                                                                                   |

## Best Practices

- When creating a new model, please add a corresponding `<model>.yml` properties
  file with that model's schema. If you are adding a new model directory, please
  create a `schema.yml` file alongside your new model(s). The schema should
  contain at least a name and data type for every column in the model. Each
  column should typically have a description as well.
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
  inner join {{ ref('foo') }} as foo on foo_bar.foo_id = foo.id
  inner join {{ ref('bar') }} as bar on foo_bar.bar_id = bar.id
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

All tables that reference a device id (except for the device table) will have
the medium length device id associated with the table, named `device_id`.
`device_id_long` will be the longest device id, and `device_id_short` will be
the shortest device id, formerly referred to as `nice_id`. `device_id_med` is an
alias for `id`.

### Dates and Times

`_at` as a column name or suffix will always indicate a `TIMESTAMP` column, and
`date` as a column name will always indicate a `DATE` type. Since we are using
Looker, not all tables need a `date` column, since it can be calculated from
`_at`. Note that some tables use a timestamp column called `date_time`, but we
are moving away from this pattern in favor of a more standard naming scheme.

## Running Locally

### Setup

To run locally, we recommend setting up a virtual environment to install the
necessary Python packages. Additionally, you will need a DBT profile configured
with Databricks connection information. We have provided a script at `init` that
will perform the necessary configuration for you. You will need to [create a
personal access
token](https://dbc-52ae8aa6-0ea9.cloud.databricks.com/sql/personal_access_tokens)
in Databricks before running this script, as it will prompt you to enter the
token.

#### Example

```
$ ./init.sh
Virtual Environment not found. Creating in /home/andrew/code/parsyl/dbt/dbt-env.
DBT profile not found. Creating at /home/andrew/.dbt/profiles.yml.

In order to create a DBT profile for parsyl, you need to generate a personal access token from: https://dbc-52ae8aa6-0ea9.cloud.databricks.com/sql/personal_access_tokens

Databricks token: SOME_TOKEN

Done.
```

### Running

After the initial setup, you will need to activate your virtual environment in your terminal before
you can use DBT:

```shell
source ./dbt-env/bin/activate
```

After this, you will be able to run `dbt`.

## DBT Cloud Setup

1. Generate a [Databricks personal access
   token](https://dbc-52ae8aa6-0ea9.cloud.databricks.com/sql/personal_access_tokens?o=817889694835938),
   and copy the value to use later.
2. Go to the [DBT Cloud](https://www.getdbt.com) website, and sign up for a free
   account.
3. When you log in, you will be prompted to set up a project.
   1. Select "Databricks" as the Database Connection
   2. Choose a name for the connection, and fill in the connection details using [the values below](#databricks-connection-info).
   3. In the _Development Credentials_ section, paste the token you created in
      Step 1 into the "Token" field, and enter `dbt_<parsyl_username>` into the
      "Schema" field.
   4. Test the connection to ensure that your configuration is valid, and
      continue if the test is successful.
   5. In the next step, select "Github" as your repository provider. Please sign
      in to GitHub if prompted.
   6. Select the `parsyl/data-team` repository.
   7. From the main nav, select "Account Settings", and click the tile for the
      project you just set up. From here, click the "Edit" button and enter
      `dbt` under the "DBT Project Subdirectory" field. Click "Save".
   8. Still within the project settings, click the link to the GitHub
      repository. Here you will find a "Deploy Key" value. Copy this and Slack
      it to [Andrew](/people/andrew-meredith). Once this is added to GitHub, you
      will be able to push changes to the repository directly from DBT Cloud.

<a id="databricks-connection-info"></a>

| Property     | Value                                    |
| ------------ | ---------------------------------------- |
| Method       | `ODBC`                                   |
| Hostname     | `dbc-52ae8aa6-0ea9.cloud.databricks.com` |
| Port         | `443`                                    |
| Organization | _empty_                                  |
| Cluster      | _empty_                                  |
| Endpoint     | `4a5d4bb7a9d34d9a`                       |
| user         | `token`                                  |
