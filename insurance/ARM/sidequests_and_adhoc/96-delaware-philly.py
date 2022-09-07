# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

shipments = pd.read_parquet(os.path.join(asset_path,'arm_shipments_mod_clean_parquet.parquet'))

# COMMAND ----------

filter_dest = shipments['Destino_final'].isin(['wilmington','philadelphia'])
filter_orig = shipments['POL_clean'].isin(['valparaiso','san antonio'])
shipments_interested = shipments[filter_dest & filter_orig]
shipments_interested['expected_time'] = shipments_interested['POD_ETA'] - shipments_interested['POL_ETD']

# COMMAND ----------

dist = shipments_interested.groupby(['POL_clean','Destino_final','expected_time'])['Product_English'].count()
dist.reset_index()

# COMMAND ----------

shipments_interested.groupby(['POL_clean','Destino_final'])['expected_time'].agg(['count','mean'])
