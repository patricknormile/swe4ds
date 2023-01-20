# Databricks notebook source
groups = spark.read.table("group")
top_level_groups = groups \
    .selectExpr("id", "company_id", "name", "description", "properties", "created_at", "updated_at", "parent_id", "ARRAY(id) AS lineage", "0 as depth") \
    .filter(groups.parent_id.isNull())

# COMMAND ----------

from pyspark.sql.functions import *

# get_hierarchy_builder takes a function, which, when given a dataframe and the depth of
# the recursion, returns a dataframe with the next set of data to accumulate.
def get_hierarchy_builder(get_next):
    def builder(acc, current, depth = 1):
        if current.count() == 0:
            return acc
        next_set = get_next(current, depth)
        return builder(acc.unionAll(next_set), next_set, depth + 1)

    return builder

build_groups_hierarchy = get_hierarchy_builder(lambda current_groups, depth: \
    current_groups.alias("parent") \
    .join(groups.alias("child"), col("parent.id") == col("child.parent_id")) \
    .select("child.id",
            "child.company_id",
            "child.name",
            "child.description",
            "child.properties",
            "child.created_at",
            "child.updated_at",
            "child.parent_id",
            concat(array("child.id"), col("parent.lineage")).alias("lineage"),
            lit(depth).alias("depth")))

groups_with_lineage_df = build_groups_hierarchy(top_level_groups, top_level_groups)

# COMMAND ----------

groups_with_lineage_df.write.saveAsTable('parsyl.prod_bronze.group_with_lineage')

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM parsyl.prod_bronze.group_with_lineage

# COMMAND ----------


