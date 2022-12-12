# Databricks notebook source
# MAGIC %sql
# MAGIC 
# MAGIC select 
# MAGIC 	a.*
# MAGIC 	,concat('https://dbc-52ae8aa6-0ea9.cloud.databricks.com/files/', substr(path_to_save from 17 for length(path_to_save) - 16)) as  dbfs_link
# MAGIC from hive_metastore.prod_bronze.arm_claims_document_links_raw as a

# COMMAND ----------

# MAGIC %sql 
# MAGIC select 
# MAGIC 	split(ACCIONES, '/')[2] as parsyl_client
# MAGIC 	,split(ACCIONES, '/')[4] as parsyl_claim
# MAGIC 	,* 
# MAGIC from arm_claims_complete_cleaned
