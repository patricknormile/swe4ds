# Databricks notebook source
# MAGIC %md
# MAGIC # Overview
# MAGIC 
# MAGIC This notebook reads from the `commodity_data.hts_raw` table that was created from uploading an export of all HTS codes from the [HTS website](https://hts.usitc.gov/current), cleans the data, and creates an explicit hierarchy from HTS codes using a [closure table](https://www.percona.com/blog/2011/02/14/moving-subtrees-in-closure-table/).

# COMMAND ----------

from pyspark.sql.functions import *
import pandas as pd

# COMMAND ----------

# MAGIC %sql
# MAGIC select
# MAGIC   vars.hts_code as hts_code,
# MAGIC   substring(vars.hts_code from 1 for 4) as root_hts_code,
# MAGIC   indent::tinyint as indent,
# MAGIC   case trim(superior)
# MAGIC     when 'true' then true
# MAGIC     else false
# MAGIC   end as superior,
# MAGIC   nullif(trim(additionalDuties), '') as additional_duties,
# MAGIC   nullif(trim(description), '') as description,
# MAGIC   nullif(trim(general), '') as general,
# MAGIC   nullif(trim(other), '') as other,
# MAGIC   nullif(trim(special), '') as special,
# MAGIC   nullif(trim(quotaQuantity), '') as quota_quantity,
# MAGIC   length(vars.hts_code) <= 7 as is_international_standard, -- six digits + single "." separator
# MAGIC   footnotes,
# MAGIC   units
# MAGIC from
# MAGIC   commodity_data.hts_raw
# MAGIC   inner join lateral (
# MAGIC     select
# MAGIC       nullif(trim(regexp_replace(htsno, '(\\.0+)+$', '')), '') as hts_code
# MAGIC   ) as vars

# COMMAND ----------

# MAGIC %md
# MAGIC # Order HTS Codes
# MAGIC 
# MAGIC The data export of HTS codes provide the results in such an order that the `indent` column creates a natural hierarchy. However, since the ordering is implicit, we cannot rely on any column providing a sort order that can be used in window functions. The `hts_code` column is not suited for this purpose because there are rows (where `superior is true`) that represent a level in the hierarchy with _no corresponding HTS code_ - that is, they act as a category for the next indent, but they have a `null` `hts_code` value.
# MAGIC 
# MAGIC Next, we create an explicit `id` column that contains a sequential id that we can use later as a natural ordering.

# COMMAND ----------

_sqldf \
    .withColumn("id", monotonically_increasing_id()) \
    .createOrReplaceTempView("hts_data_intermediate")

# COMMAND ----------

# MAGIC %sql
# MAGIC select
# MAGIC   id,
# MAGIC   -- Since there are "superior" records that describe a subcategory witout designating an HTS code, we need to
# MAGIC   -- carry the previous HTS code through to the superior records so that subsequent window computations work correctly.
# MAGIC   case
# MAGIC     -- We use `max` instead of `lag` because there are cases where there are multiple superior records in a row,
# MAGIC     -- so a lag() on any superior record after the first in a series would return a null value.
# MAGIC     when superior then max(hts_code) over(order by id asc rows between 9 preceding and current row)
# MAGIC     else hts_code
# MAGIC   end as hts_code,
# MAGIC   case
# MAGIC     when superior then max(root_hts_code) over(order by id asc rows between 9 preceding and current row)
# MAGIC     else root_hts_code
# MAGIC   end as root_hts_code,
# MAGIC   indent,
# MAGIC   superior
# MAGIC from
# MAGIC   hts_data_intermediate
# MAGIC order by
# MAGIC   id asc

# COMMAND ----------

# MAGIC %md
# MAGIC Next, we need to create a table mapping the integer ids to the `root_hts_code` so that we can join this temp table back in when creating our final tables so that we can provide a root_hts_code for superior records.

# COMMAND ----------

_sqldf.select("id", "root_hts_code").createOrReplaceTempView("id_root_hts_code_mapping")

# COMMAND ----------

# MAGIC %md
# MAGIC # Create Hierarchy
# MAGIC 
# MAGIC Build a closure table of HTS codes that can be used in subsequent steps as well as on its own for flexible querying.
# MAGIC 
# MAGIC This closure table will contain a triple, `(descendent_id, ancestor_id, distance)` for every reflexive (self relation), direct (parent-child relation), or transitive (ancestor-descendent) relation expressed in the hierarchy. This process effectively unrolls the recursive process of traversing the hierarchy from any point such that traversals may be performed non-recursively.

# COMMAND ----------

df = _sqldf.toPandas()
tbl = df.to_dict('records')

# COMMAND ----------

# Keep track of the most recently-seen id for each level of the hierarchy.
# This will be used to set the parent id whenever the indent decreases.
last_id_per_indent = {}
# Create a mapping of child id -> parent id. This dict can be recursively probed to walk up
# the hierarchy. For top-level rows, an explicit parent id of `None` is used.
parent_links = {} # map of child id -> parent id
for row in tbl:
    id = row['id']
    indent = row['indent']
    last_id_per_indent[indent] = id
    if indent > 0:
        prev_indent = indent-1
        parent_links[id] = last_id_per_indent[prev_indent]
    else:
        parent_links[id] = None


# COMMAND ----------

# Recursively walk the parent chain, collecting ancestors of a given id.
def walk(links, id, accum):
    accum.append(id)
    parent_id = links[id]
    if parent_id is None:
        return accum
    return walk(links, parent_id, accum)

# Given a list of ids expressing child, return a list of triples with (descendent_id, ancestor_id, distance).
# A self-link is created to simplify queries that should include the descendent element.
def heritage_links(ids):
    descendent_id = ids[0]
    links = [
        (descendent_id, descendent_id, 0) # self-link
    ]
    distance = 1
    for ancestor_id in ids[1:]:
        links.append((descendent_id, ancestor_id, distance))
        distance += 1
    return links

# COMMAND ----------

closure = []
for id in parent_links.keys():
    closure += heritage_links(walk(parent_links, id, []))
closure_df = pd.DataFrame(closure, columns =['descendent_id', 'ancestor_id', 'distance'])

# COMMAND ----------

spark.createDataFrame(closure_df) \
    .createOrReplaceTempView("hts_closure_intermediate")

# COMMAND ----------

# MAGIC %md
# MAGIC # Create Output Tables
# MAGIC 
# MAGIC Finally, we create delta lake tables from our `hts_data_intermediate` and `hts_closure_intermediate` views. The only change that we make is to convert from a monotonically-increasing id to a hash-based surrogate key for consistency. We also remove the `indent` column from the hts data, since all of the information it conveyed is now in the closure table.

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace table commodity_data.hts_data as (
# MAGIC   select
# MAGIC     xxhash64('hts_data:' || i.id::string) as id,
# MAGIC     i.* except(id, indent, root_hts_code),
# MAGIC     i.indent as level,
# MAGIC     m.root_hts_code
# MAGIC   from 
# MAGIC     hts_data_intermediate as i
# MAGIC     left outer join id_root_hts_code_mapping as m on i.id = m.id
# MAGIC )

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace table commodity_data.hts_closure as (
# MAGIC   select
# MAGIC     xxhash64('hts_data:' || ancestor_id::string) as ancestor_id,
# MAGIC     xxhash64('hts_data:' || descendent_id::string) as descendent_id,
# MAGIC     distance
# MAGIC   from 
# MAGIC     hts_closure_intermediate
# MAGIC )

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Test the closure table we just created with a query to get the lineage of HTS Code "0302.71.11"
# MAGIC select
# MAGIC   ancestor.id,
# MAGIC   ancestor.hts_code,
# MAGIC   ancestor.root_hts_code,
# MAGIC   ancestor.description
# MAGIC from
# MAGIC   commodity_data.hts_data as child
# MAGIC   inner join commodity_data.hts_closure as link on child.id = link.descendent_id
# MAGIC   inner join commodity_data.hts_data as ancestor on link.ancestor_id = ancestor.id
# MAGIC where child.hts_code = '0302.71.11'
# MAGIC order by link.distance desc;

# COMMAND ----------

# MAGIC %sql
# MAGIC drop view if exists hts_data_intermediate;
# MAGIC drop view if exists hts_closure_intermediate;
# MAGIC drop view if exists id_root_hts_code_mapping;
