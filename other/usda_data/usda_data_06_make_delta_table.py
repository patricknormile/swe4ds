# Databricks notebook source
# MAGIC %run "./usda_data_config"

# COMMAND ----------

old_df = pd.read_parquet(os.path.join(usda_table_path,'commodity_report_pn'))
save_df = spark.createDataFrame(old_df)
usda_bronze_path = 'parsyl.prod_bronze.usda_commodity_volume_report'
(
    save_df
    .write
    .format('delta')
    .mode('overwrite')
    .saveAsTable(usda_bronze_path)
)
