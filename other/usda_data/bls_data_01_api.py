# Databricks notebook source
# MAGIC %run "./usda_data_config"

# COMMAND ----------

# MAGIC %md # Farm producer price index
# MAGIC
# MAGIC Guide to PPI seriesid - https://www.bls.gov/help/hlpforma.htm
# MAGIC
# MAGIC Guide to using API - https://www.bls.gov/developers/api_signature_v2.htm#all
# MAGIC
# MAGIC Parsyl needs to be renewed annually (created 10/10/2022)
# MAGIC
# MAGIC api key gets 500 requests per day
# MAGIC
# MAGIC ### Producer Price Index
# MAGIC
# MAGIC From : https://www.bls.gov/ppi/overview.htm
# MAGIC
# MAGIC The Producer Price Index (PPI) is a family of indexes that measures the average change over time in selling prices received by domestic producers of goods and services. PPIs measure price change from the perspective of the seller. This contrasts with other measures, such as the Consumer Price Index (CPI), that measure price change from the purchaser's perspective. Sellers' and purchasers' prices may differ due to government subsidies, sales and excise taxes, and distribution costs.

# COMMAND ----------

import requests
import json
import random, string
from io import StringIO


dbutils.widgets.dropdown("redo", "no", ["no","yes"])
redo = dbutils.widgets.get("redo") == "yes"

# COMMAND ----------

# MAGIC %run "./bls_data_api_functions"

# COMMAND ----------

groupdf, itemdf = make_groupitem_tables()
if redo :

    groupdf.to_parquet(os.path.join(usda_table_path,'bls_group_ids'))
    itemdf.to_parquet(os.path.join(usda_table_path,'bls_item_ids'))
else :
    groupdf = pd.read_parquet(os.path.join(usda_table_path,'bls_group_ids'))
    itemdf = pd.read_parquet(os.path.join(usda_table_path,'bls_item_ids'))

# farm price indices
farm_items = itemdf[(itemdf['group_code']=='01')&(itemdf['item_code']!='-')]['item_code'].values
series = [make_series('WP','U','01',x) for x in farm_items]
farm_items = api_series_query(series, 2016,2022)
if redo :
    farm_items.to_parquet(os.path.join(usda_table_path,'bls_time_series_farm'))

#final demand food exports
final_demand_food_exports = api_series_query(make_series('WP','U','FD','4113'),2016,2022)
if redo:
    final_demand_food_exports.to_parquet(os.path.join(usda_table_path,'bls_time_series_fd_food_exports'))

# COMMAND ----------

# MAGIC %md
# MAGIC # Save Data in prod_bronze

# COMMAND ----------

if redo :
    # Farm Products
    farm_df = spark.read.parquet(os.path.join(usda_table_path,'bls_time_series_farm').replace('/dbfs/','dbfs:/'))
    save_loc_farm = 'parsyl.prod_bronze.bls_farm_products_ppi'
    (farm_df
     .write
     .format('delta')
     .mode('overwrite')
     .saveAsTable(save_loc_farm)
    )

    # Final Demand Food Exports
    fd_food_df = spark.read.parquet(os.path.join(usda_table_path,'bls_time_series_fd_food_exports').replace('/dbfs/','dbfs:/'))
    save_loc_fdfood = 'parsyl.prod_bronze.bls_final_demand_food_exports_ppi'
    (fd_food_df
     .write
     .format('delta')
     .mode('overwrite')
     .saveAsTable(save_loc_fdfood)
    )

    # Group mapping
    group_df = spark.read.parquet(os.path.join(usda_table_path,'bls_group_ids').replace('/dbfs/','dbfs:/'))
    save_loc_group = 'parsyl.prod_bronze.bls_group_mapping'
    (group_df
     .write
     .format('delta')
     .mode('overwrite')
     .saveAsTable(save_loc_group)
    )

    # item mapping
    item_df = spark.read.parquet(os.path.join(usda_table_path,'bls_item_ids').replace('/dbfs/','dbfs:/'))
    save_loc_item = 'parsyl.prod_bronze.bls_item_mapping'
    (item_df
     .write
     .format('delta')
     .mode('overwrite')
     .saveAsTable(save_loc_item)
    )
