---
title: "DBT"
date: 2022-05-16T08:57:15-06:00
---

We make heavy use of DBT for SQL-oriented data transformations. If a pipeline
can be written as one or more SQL models, then it probably should be. We use
Spark and custom code when to ingest data that does not live in Databricks and
to perform complex transformations, but for everything else, we use DBT.

### Testing

When you add a new `table` or `incremental` model, please ensure that before you open a PR, the `materialzed` config is set to `view` for non-production environments so that PR checks do not take too long. For example, the following is an appropriate configuration for an incremental model:

```jinja2
{{
    config(
        materialized=('incremental' if target.name == 'prod' else 'view'),
        unique_key='id'
    )
}}
```

However, before you push your PR, please hard-code the materialization for the
purpose of testing your model and perform a `dbt run`. If developing an
`incremental` model, please run `dbt run` twice so that you are able to verify
the behaviour of your model under both the initial build and the incremental
build.

### Operations

#### Manually Rebuilding Production Models

There is a GitHub Actions Workflow that can be used to trigger a full refresh of
a production model
[here](https://github.com/parsyl/data-team/actions/workflows/dbt-rebuild-model.yml).
This action is useful because it does not require everyone to have production
credentials installed locally.

