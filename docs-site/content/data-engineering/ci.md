---
title: "CI"
date: 2022-06-20T09:57:22-06:00
---

A brief overview of all of our CI workflows is given below. When adding a new
workflow or modifying an existing one, please update this document.

<!-- TODO: Add a CI check that ensures that this document contains every workflow -->

<!--
TODO:
    - Create metrics for CI jobs, and track them.
-->

### Build Docs

**Source:** [.github/workflows/build-docs.yml](https://github.com/parsyl/data-team/blob/dev/.github/workflows/build-docs.yml)

**Description:** This workflow builds the static documentation site that you are
currently reading whenever files under `docs-site` change. The site is built
using Hugo, deployed to S3, and has CloudFront distribution cache cleared.

### DBT: Rebuild Prod Model

**Source:** [.github/workflows/dbt-rebuild-model.yml](https://github.com/parsyl/data-team/blob/dev/.github/workflows/dbt-rebuild-model.yml)

**Description:** This workflow is manually triggered and allows the user to
rebuild one or more DBT models in production be specifying a selector. This is
most often used to rebuild an incremental model whose definition has changed.

### DBT: Rebuild Prod Schemas

**Source:** [.github/workflows/dbt-rebuild-prod-schemas.yml](https://github.com/parsyl/data-team/blob/dev/.github/workflows/dbt-rebuild-prod-schemas.yml)

**Description:** This workflow destroys our production `gold` and `silver`
schemas (see [DBT Docs](https://dbt.data.parsyl.com) for an explanation of these
schemas) and recreates them from scratch. It runs weekly on the weekend so as to
minimize the impact of production downtime.

### DBT: PR Check

**Source:** [.github/workflows/pr-check-dbt.yml](https://github.com/parsyl/data-team/blob/dev/.github/workflows/pr-check-dbt.yml)

**Description:** This workflow runs as a PR check on commit to a PR into the
`dev` branch for any PR that contains changes to DBT code. It runs DBT and tests
against a PR-specific database in Databricks.


### DBT: Run on Merge

**Source:** [.github/workflows/dbt-run-on-merge.yml](https://github.com/parsyl/data-team/blob/dev/.github/workflows/dbt-run-on-merge.yml)

**Description:** This workflow runs DBT against the production target whenever a PR containing dbt changes is merged into `dev`. It also builds DBT docs and pushes them to S3 to be viewed [here](https://dbt.data.parsyl.com).

### DBT: Update Materialized Models

**Source:** [.github/workflows/refresh-dbt.yml](https://github.com/parsyl/data-team/blob/dev/.github/workflows/refresh-dbt.yml)

**Description:** This workflow rebuilds `materialized` and `incremental` models
periodically so that they do not become stale.


### PR Check Cleanup

**Source:** [.github/workflows/pr-check-cleanup.yml](https://github.com/parsyl/data-team/blob/dev/.github/workflows/pr-check-cleanup.yml)

**Description:** This workflow cleans up any resources that were created by PR checks that do not need to be retained:

- Databricks PR schema

### Sync LookML

**Source:** [.github/workflows/sync-lookml.yml](https://github.com/parsyl/data-team/blob/dev/.github/workflows/sync-lookml.yml)

**Description:** This workflow runs whenever LookML code is changed in the data
team repository and commits it to the
[LookML](https://github.com/parsyl/data-lookml) repository managed by Looker.
There is a [corresponding
workflow](https://github.com/parsyl/data-lookml/blob/main/.github/workflows/sync.yml)
in that repository that pushes changes made in Looker to the `data-team`
repository.

### Update Databricks: Dev

**Source:** [.github/workflows/update-databricks-dev.yml](https://github.com/parsyl/data-team/blob/dev/.github/workflows/update-databricks-dev.yml)

**Description:** This workflow triggers Databricks to perform a pull of the data
team repository in the `Dev` environment whenever new code is pushed to the
`dev` branch.

### Update Databricks: Main

**Source:** [.github/workflows/update-databricks-main.yml](https://github.com/parsyl/data-team/blob/dev/.github/workflows/update-databricks-main.yml)

**Description:** This workflow triggers Databricks to perform a pull of the data
team repository in the `Production` environment whenever new code is pushed to
the `main` branch.
