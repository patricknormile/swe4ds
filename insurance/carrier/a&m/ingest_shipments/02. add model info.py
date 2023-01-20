# Databricks notebook source
# MAGIC %run "./ingest_config"

# COMMAND ----------

#model_df = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/model_info.p').reset_index()
#model_df_spark = spark.createDataFrame(model_df).select('index','model')

#save_model_path = 'parsyl.prod_bronze.carrier_model_info'
#model_df_spark.write.format("delta").mode('overwrite').saveAsTable(save_model_path)

# COMMAND ----------

# save table in here
dbutils.notebook.run('./91-samples-for-stuart')
