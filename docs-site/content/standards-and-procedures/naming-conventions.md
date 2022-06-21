---
title: "Naming Conventions"
date: 2022-06-20T14:41:56-06:00
---

## Notebooks

- Interactive notebooks names should be human-readable.
- Notebooks that are only triggered as part of a [notebook
  workflow](https://docs.databricks.com/notebooks/notebook-workflows.html)
  should follow the [Files and Directories](#files-and-directories) conventions.

## Files and Directories

- Other than notebooks, all files and directories should use `kebab-case`.
  Because some assets in DBFS as well as the code repository can be accessed
  using a URL, they should contain only URL-safe characters.
- File and directory names should typically use `lowercase`. Uppercase
  characters may be used, but we must not include two files whose names differ
  only in case in the same directory.

## Database Objects

- Tables should be `snake_case`.
- Tables should be named in a singular form, e.g. `product` instead of `products`.
- Columns should be `snake_case`.
- Columns that are only meant to be used programmatically and do not add to the
  semantics of a table should be prefixed by two underscores (`__`). For
  example, the [Postgres CDC](/data-engineering/postgres-cdc/) process uses
  `__as_of` and `__until` columns to determine when a row is valid.
- Columns and tables should not use SQL keywords as their name. For example, a
  column indicating when an event occurred should not be named `timestamp`. A better name would be `occurred_at`.

{{< hint info >}}
**Note**
For tables imported or created from external sources, the naming convention need
not be followed. In general, bronze tables should reflect the naming convention
of whatever source they came from, and any renaming should be done in a silver
table.
{{< /hint >}}
