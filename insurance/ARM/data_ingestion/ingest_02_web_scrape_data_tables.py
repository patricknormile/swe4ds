# Databricks notebook source
# MAGIC %md # Load tables from web scrape into prod_bronze

# COMMAND ----------

# MAGIC %run "../arm_config"

# COMMAND ----------

df_file_paths = pd.read_parquet(os.path.join(tables_dir, 'file_links_with_full_path.parquet'))
clm_adtl = pd.read_parquet(os.path.join(tables_dir, 'extract_additional_tables.parquet'))
clm_basic = pd.read_parquet(os.path.join(tables_dir, 'extract_tables_claims.parquet'))
df_clients = pd.read_parquet(os.path.join(tables_dir, 'client_info_table.parquet'))

df_file_paths.columns = [re.sub('(^_|_$|-|:|/|\s)','_', x.rstrip()) for x in df_file_paths.columns]
clm_adtl.columns = [re.sub('(^_|_$|-|:|/|\s)','_', x.rstrip()) for x in clm_adtl.columns]
clm_basic.columns = [re.sub('(^_|_$|-|:|/|\s)','_', x.rstrip()) for x in clm_basic.columns]
df_clients.columns = [re.sub('(^_|_$|-|:|/|\s)','_', x.rstrip()) for x in df_clients.columns]

df_clients_spark = spark.createDataFrame(df_clients)
df_claim_basic_spark = spark.createDataFrame(clm_basic)
df_claim_adtl_spark = spark.createDataFrame(clm_adtl)
df_claim_paths_spark = spark.createDataFrame(df_file_paths)

clients_name = 'parsyl.prod_bronze.arm_clients_raw'
claim_basic_name = 'parsyl.prod_bronze.arm_claims_web_basic_raw'
claim_adtl_name = 'parsyl.prod_bronze.arm_claims_web_adtl_raw'
claim_files_name = 'parsyl.prod_bronze.arm_claims_document_links_raw'


# save tables to prod_bronze
(df_clients_spark
 .write
 .format('delta')
 .mode('overwrite')
 .saveAsTable(clients_name)
)

(df_claim_basic_spark
 .write
 .format('delta')
 .mode('overwrite')
 .saveAsTable(claim_basic_name)
)

(df_claim_adtl_spark
 .write
 .format('delta')
 .mode('overwrite')
 .saveAsTable(claim_adtl_name)
)

(df_claim_paths_spark
 .write
 .format('delta')
 .mode('overwrite')
 .saveAsTable(claim_files_name)
)
