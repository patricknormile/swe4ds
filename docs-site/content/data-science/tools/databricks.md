---
title: "Databricks"
date: 2022-04-18T21:52:34-06:00
---

We use Databricks as the central component of our data platform. It is both the
source of truth for our data as well as the service that we use to run most data
science and engineering workloads.

## Conventions

### DBFS

When storing/loading data on DBFS, we tend to use the following naming
convention for data:

```
dbfs:/models/<environment>/<project>/<path>
```

- `environment`: `Dev`, `Production`, or your Parsyl email username if running
  a per-user checked out repo.
- `project`: An identifier for the project that consumes this data.
- `path`: Filename or path to file. Avoid nesting files too deeply.

However, for assets that you would like to make public, we use the following
pattern instead:

```
dbfs:/FileStore/projects/<environment>/<project>/<path>
```

There are utilities in
[shared/dbenv.py](https://github.com/parsyl/data-team/blob/dev/shared/dbenv.py)
that will generate environment-appropriate paths. This utility also allows for
environment-appropriate database names and URLs to public assets.
