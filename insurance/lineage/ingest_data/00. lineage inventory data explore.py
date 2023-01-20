# Databricks notebook source
# MAGIC %run "./lineage_config"

# COMMAND ----------

in_files = files_under(base_dbfs_in_path[5:])
in_files

# COMMAND ----------

# MAGIC %md # Load tables

# COMMAND ----------

first_time = False
if first_time :
    dfs = [pd.read_csv(x.replace('dbfs:','/dbfs')) for x in in_files]
    big_df = pd.concat(dfs)
    time_cols = ['received_datetime', 'shipped_datetime']
    big_df[time_cols] = big_df[time_cols].apply(pd.to_datetime)
    str_cols = big_df.select_dtypes('object').columns
    big_df[str_cols] = big_df[str_cols].astype(str)
    spark_df = spark.createDataFrame(big_df)
    permanent_table_name = "parsyl.prod_bronze.lineage_inventory"
    spark_df.write.format("delta").mode('overwrite').saveAsTable(permanent_table_name)
else :
    spark_df = sqlContext.sql('select * from parsyl.prod_bronze.lineage_inventory')
