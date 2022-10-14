---
title: "Change Management"
date: 2022-10-07T13:11:38-06:00
---

# Change Management

## Procedures

## Renaming a column

If a column that is only referenced by Looker is renamed, then the following
steps should be performed to ensure that dashboards or looks referencing the old
column continue to function.

*1. Rename the column in the dbt model and update the corresponding YAML file.*

```diff
--- a/dbt/models/silver/my_model.sql
+++ b/dbt/models/silver/my_model.sql
 select
     id,
-    industry,
+    industry as market,
     referrer_id

--- a/dbt/models/silver/my_model.yml
+++ b/dbt/models/silver/my_model.yml
     data_type: string
     description: Primary key
-  - name: industry
+  - name: market
     data_type: string
     description: Business vertical categorization
```

*2. Update LookML to reference the new column, hide the deprecated dimensions
and measures, and tag them `deprecated`.*

```diff
--- a/lookml/views/my_model.view.lkml
+++ b/lookml/views/my_model.view.lkml
   dimension: industry {
     type: string
-    sql: ${TABLE}.industry ;;
+    hidden: yes
+    tags: ["deprecated"]
+    sql: ${TABLE}.market ;;
+  }
+
+  dimension: market {
+    type: string
+    sql: ${TABLE}.market ;;
   }
```

Note that the `sql` property of the deprecated dimensions/measures should
reference the _new_ column name, otherwise, dashboards can break.

We also recommend moving all deprecated objects to the end of the file.

*3. Update any other LookML files that reference the deprecated column.*

```diff
--- a/lookml/parsyl.model.lkml
  explore: some_explore {
    from: my_model
    fields: [
      id,
      name,
-     industry,
+     market,
      created_at,
```

## Deprecating a column

If Looker is the only exposure for the column, take the following steps:

*1. Rename the column in the dbt model and update the corresponding YAML file.*


```diff
--- a/dbt/models/silver/my_model.sql
+++ b/dbt/models/silver/my_model.sql
 select
     id,
-    industry,
+    industry__deprecated,
     referrer_id

--- a/dbt/models/silver/my_model.yml
+++ b/dbt/models/silver/my_model.yml
     data_type: string
     description: Primary key
-  - name: industry
+  - name: industry__deprecated
     data_type: string
-    description: Business vertical categorization
+    description: (deprecated) Business vertical categorization. Not updated after 2022-10-28.
```


*2. Update LookML to reference the new column, hide the deprecated dimensions and measures, and tag them `deprecated`.*


```diff
--- a/lookml/views/my_model.view.lkml
+++ b/lookml/views/my_model.view.lkml
   dimension: industry {
     type: string
-    sql: ${TABLE}.industry ;;
+    hidden: yes
+    tags: ["deprecated"]
+    sql: ${TABLE}.industry__deprecated ;;
   }
```

We plan to support analysis of query history that will let us know when any
deprecated column has not been used for a certain amount of time and can be
removed entirely.

## Renaming a table

*1. Rename the dbt model and corresponding yaml file.*

```diff
--- a/dbt/models/silver/old.sql
+++ b/dbt/models/silver/new.sql

--- a/dbt/models/silver/old.yml
+++ b/dbt/models/silver/new.yml
  version: 2
  models:
- - name: old
+ - name: new
    description: Some model...
```

*2. Rename the Looker view to match the new table name, and update table
references.*

```diff
--- /dev/null
+++ b/lookml/views/new.view.lkml
+view: new {
+  sql_table_name: prod_silver.new ;;
+
+  # ~CUT~
```

*3. Create a new Looker view with the name of the deprecated table, and extend
the new view using an aliased subquery.*

The example diff is clearer than the description - I promise!

```diff
--- a/lookml/views/old.view.lkml
+++ b/lookml/views/old.view.lkml
+ include: "new.view"
+ view: old {
+   extends: [new]
+   derived_table: {
+     sql: select * from prod_silver.new as old__deprecated ;;
+   }
+ }
- # ~CUT~ Old model code removed from diff.
```

By adding a `<old table name>__deprecated` alias, we can identify queries that
reference the old view. It prevents any existing non-versioned dashboards or
looks from breaking.

*4. Update all references in LookML that pointed to the old view to use the new
view instead.*

Update explores, LookML dashboards, etc. This is best done from the `data-team`
repository rather than Looker directly. Find and replace is your friend.

## Deprecating a Dashboard

If an entire dashboard has been deprecated (due to lack of use, or migration to 
LookML dashboard format), take the following steps. Only take the following steps
if the dashboard is either no longer in use, or has been replaced. 

*1. Rename the dashboard with a -deprecated tag at the end of the name.
*2. Move the dashboard to the "Deprecated Items" folder in the "Shared Folders" space.
*3. Alert relevant stakeholders that may need to know where the new version of a dashboard lives, if relevant.


## TODO

- Consider creating a "data exposures" dashboard that lists all of the places
that consume a query. Rely on: GitHub, DBT exposures, Looker (LookML + API),
Databricks API
