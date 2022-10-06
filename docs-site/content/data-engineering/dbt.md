---
title: "DBT"
date: 2022-05-16T08:57:15-06:00
---

We make heavy use of DBT for SQL-oriented data transformations. If a pipeline
can be written as one or more SQL models, then it probably should be. We use
Spark and custom code when to ingest data that does not live in Databricks and
to perform complex transformations, but for everything else, we use DBT.

### Operations

#### Manually Rebuilding Production Models

There is a GitHub Actions Workflow that can be used to trigger a full refresh of
a production model
[here](https://github.com/parsyl/data-team/actions/workflows/dbt-rebuild-model.yml).
This action is useful because it does not require everyone to have production
credentials installed locally.

### Performing a Partial Run

The script at `dbt/scripts/download-state` downloads the latest dbt run state
that has been uploaded for a given branch. It will place the state in
`dbt/state/<branch>`.

We can then run `dbt <run|test> --state state/my-branch --defer -s some-model`

Additionally, we can use the selector `state:modified+` to run the models that
have changed (or are new) since the last run.

