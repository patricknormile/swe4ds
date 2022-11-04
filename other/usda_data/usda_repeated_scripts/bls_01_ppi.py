# Databricks notebook source
# MAGIC %run "../usda_data_config"

# COMMAND ----------

# MAGIC %run "../bls_data_api_functions"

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
from datetime import datetime
import time
expire_time = datetime(2023,10,9)
now = datetime.now()
end_year = now.year

assert now <= expire_time, "New API Key is needed"


######## Group & Item DFs
groupdf, itemdf = make_groupitem_tables()
groupdf['update_datetime'] = now
itemdf['update_datetime'] = now
group_df_spark = spark.createDataFrame(groupdf)
save_loc_group = 'prod_bronze.bls_group_mapping'
(group_df_spark
 .write
 .format('delta')
 .mode('overwrite')
 .saveAsTable(save_loc_group)
)

# item mapping
item_df_spark = spark.createDataFrame(itemdf)
save_loc_item = 'prod_bronze.bls_item_mapping'
(item_df_spark
 .write
 .format('delta')
 .mode('overwrite')
 .saveAsTable(save_loc_item)
)


######### PPI Tables
#### Farm items
farm_items = itemdf[(itemdf['group_code']=='01')&(itemdf['item_code']!='-')]['item_code'].values
series = [make_series('WP','U','01',x) for x in farm_items]
farm_df = api_series_query(series, 2016,2022)
farm_df['series_requested_datetime'] = now
farm_df.to_parquet(os.path.join(usda_table_path,'bls_time_series_farm'), index=False)
farm_df_spark = spark.read.parquet(os.path.join(usda_table_path,'bls_time_series_farm').replace('/dbfs/','dbfs:/'))
save_loc_farm = 'prod_bronze.bls_farm_products_ppi'
(farm_df_spark
 .write
 .format('delta')
 .mode('overwrite')
 .saveAsTable(save_loc_farm)
)

#### Processed Foods
proc_items = itemdf[(itemdf['group_code']=='02')&(itemdf['item_code']!='-')]['item_code'].values
series = [make_series('WP','U','02',x) for x in proc_items]
proc_df = api_series_query(series, 2016,2022)
proc_df['series_requested_datetime'] = now
proc_df.to_parquet(os.path.join(usda_table_path,'bls_time_series_processed'), index=False)
proc_df_spark = spark.read.parquet(os.path.join(usda_table_path,'bls_time_series_processed').replace('/dbfs/','dbfs:/'))
save_loc_proc = 'prod_bronze.bls_processed_products_ppi'
(proc_df_spark
 .write
 .format('delta')
 .mode('overwrite')
 .saveAsTable(save_loc_proc)
)


### Final demand
groups, items = ['FD','ID5','ID5','ID5','ID5','PFF'], ['4113','1111','2111','3111','4111','PLUS02']
demand_series = [make_series('WP','U',x,y) for x,y in zip(groups,items)]
final_demand_food_exports = api_series_query(demand_series,2016,2022)
final_demand_food_exports['series_requested_datetime'] = now
final_demand_food_exports.to_parquet(os.path.join(usda_table_path,'bls_time_series_fd_food_exports'), index=False)
fd_food_df = spark.read.parquet(os.path.join(usda_table_path,'bls_time_series_fd_food_exports').replace('/dbfs/','dbfs:/'))
save_loc_fdfood = 'prod_bronze.bls_final_demand_food_exports_ppi'
(fd_food_df
 .write
 .format('delta')
 .mode('overwrite')
 .saveAsTable(save_loc_fdfood)
)
