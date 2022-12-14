# Databricks notebook source
# MAGIC %sql
# MAGIC select
# MAGIC   trim(regexp_replace(htsno, '(\\.0+)+$', '')) as hts_code,
# MAGIC   indent::tinyint as indent,
# MAGIC   trim(superior) = 'true' as superior,
# MAGIC   trim(additionalDuties) as additional_duties,
# MAGIC   trim(description) as description,
# MAGIC   trim(general) as general,
# MAGIC   trim(other) as other,
# MAGIC   trim(special) as special,
# MAGIC   trim(quotaQuantity) as quota_quantity,
# MAGIC   footnotes,
# MAGIC   units
# MAGIC from prod_bronze.hts_data

# COMMAND ----------

from pyspark.sql.functions import *

# COMMAND ----------

# MAGIC %md
# MAGIC # Order HTS Codes
# MAGIC 
# MAGIC The data export of HTS codes provide the results in such an order that the `indent` column creates a natural hierarchy. However, since the ordering is implicit, we cannot rely on any column providing a sort order that can be used in window functions. The `hts_code` column is not suited for this purpose because there are rows (where `superior is true`) that represent a level in the hierarchy with _no corresponding HTS code_ - that is, they act as a category for the next indent, but they have a `null` `hts_code` value.
# MAGIC 
# MAGIC Next, we create an explicit `id` column that contains a sequential id that we can use later as a natural ordering in window functions.

# COMMAND ----------

_sqldf \
    .withColumn("id", monotonically_increasing_id()) \
    .createOrReplaceTempView("hts_code_with_ids")

# COMMAND ----------

# MAGIC %md
# MAGIC # Create Hierarchy
# MAGIC 
# MAGIC Build a closure table of HTS codes that can be used in subsequent steps as well as on its own for flexible querying.

# COMMAND ----------

# MAGIC %sql
# MAGIC with with_ctr as (
# MAGIC   select
# MAGIC     * except (hts_code),
# MAGIC     -- Since there are "superior" records that describe a subcategory witout designating an HTS code, we need to
# MAGIC     -- carry the previous HTS code through to the superior records so that subsequent window computations work correctly.
# MAGIC     case
# MAGIC       when superior then lag(hts_code) over(order by id asc)
# MAGIC       else hts_code
# MAGIC     end as hts_code,
# MAGIC     -- Create a flag that gets set every time the indent level changes.
# MAGIC     case
# MAGIC       when indent <> lag(indent) over(order by id asc) then 1
# MAGIC       else 0
# MAGIC     end as indent_ctr
# MAGIC   from hts_code_with_ids
# MAGIC ),
# MAGIC -- with_group as (
# MAGIC --   select
# MAGIC --     * except(indent_ctr),
# MAGIC --     -- Using the flag from the previous CTE, create a counter that gets incremented every
# MAGIC --     -- time the indent level changes.
# MAGIC --     sum(indent_ctr) over (order by id asc rows between unbounded preceding and current row) as indent_group
# MAGIC --   from
# MAGIC --     with_ctr
# MAGIC -- ),
# MAGIC with_parent as (
# MAGIC   select
# MAGIC     *,
# MAGIC     last_value (
# MAGIC       case
# MAGIC         when indent = with_ctr.indent-1 then hts_code
# MAGIC       end
# MAGIC     , true) ignore nulls over (
# MAGIC       order by id asc
# MAGIC     ) as parent_code
# MAGIC   from
# MAGIC     with_ctr
# MAGIC ),
# MAGIC n_0 as (
# MAGIC   select
# MAGIC     *,
# MAGIC     array(description) as desc_path
# MAGIC   from with_parent
# MAGIC   where indent = 0
# MAGIC )
# MAGIC select
# MAGIC   -- *
# MAGIC   hts_code, indent, parent_code
# MAGIC from with_parent 
# MAGIC order by id asc

# COMMAND ----------



# COMMAND ----------

spark.catalog.dropTempView("hts_code_with_ids")
