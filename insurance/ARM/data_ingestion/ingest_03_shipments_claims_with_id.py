# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

# MAGIC %md
# MAGIC # Purpose
# MAGIC
# MAGIC Ingest the shipments/claims table into prod_bronze so there can be a link between the matched table & the source shipments
# MAGIC
# MAGIC The table in dbfs has the index level link but the excel table does not

# COMMAND ----------

# MAGIC %md
# MAGIC ## Shipments

# COMMAND ----------

ship_in = pd.read_parquet(os.path.join(asset_path,'arm_shipments_mod_clean_parquet.parquet'))
ship_in.columns = [re.sub('(^_|_$|-|:|/|\s)','_', x.rstrip()) for x in ship_in.columns]
ship_spark = spark.createDataFrame(ship_in.reset_index().rename({'index':'ship_id'},axis=1))
save_loc_shipments = 'parsyl.prod_bronze.arm_shipments_excel_source_cleaned'
(ship_spark
 .write
 .format('delta')
 .mode('overwrite')
 .saveAsTable(save_loc_shipments)
)

# COMMAND ----------

clms_in = pd.read_parquet(os.path.join(asset_path,'arm_clms_mod_clean_parquet.parquet'))
clms_in.columns = [re.sub('(^_|_$|-|:|/|\s)','_', x.rstrip()) for x in clms_in.columns]
clms_spark = spark.createDataFrame(clms_in.reset_index().rename({'level_0':'claim_id'},axis=1))
save_loc_claims = 'parsyl.prod_bronze.arm_claims_complete_cleaned'
(clms_spark
 .write
 .format("delta")
 .mode('overwrite')
 .saveAsTable(save_loc_claims)
)
