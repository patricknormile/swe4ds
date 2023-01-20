# Databricks notebook source
# MAGIC %md
# MAGIC This notebook updates the `*__history` tables used by the Postgres CDC process.
# MAGIC
# MAGIC ### Problem:
# MAGIC
# MAGIC When we originally started capturing Postgres data, the initial batch of data for each table had its `__as_of` column set to the current timestamp. This carries the semantics of the rows not existing in the past.
# MAGIC
# MAGIC ### Solution:
# MAGIC
# MAGIC Update all records in the original batch to have an as-of date of `1970-01-01T00:00:00Z`. Since we do not know when a row was originally created, we say that all rows that existed at the point of insert have "always" existed.

# COMMAND ----------

tbl_df = spark.sql("show tables in prod_bronze like '*__history'").select('tableName').toPandas()
tbl_names = list(tbl_df['tableName'])

# COMMAND ----------

for name in tbl_names:
    sql = f"""update parsyl.prod_bronze.{name}
set __as_of = to_timestamp(0)
where __as_of = (SELECT min(__as_of) FROM parsyl.prod_bronze.{name})"""
    spark.sql(sql)
    print(f"Updated: {name}")
