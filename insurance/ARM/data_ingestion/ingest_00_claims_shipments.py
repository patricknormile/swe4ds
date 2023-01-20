# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

# MAGIC %md # Ingest claims into bronze

# COMMAND ----------

in_files = files_under(base_dbfs_in_path[5:])
in_files

# COMMAND ----------

assert in_files[-2] == 'dbfs:/FileStore/shared_uploads/pnormile@parsyl.com/arm_data/input_data/DATA_ARM__1_.xlsx'
clms_in = pd.read_excel(in_files[-2].replace('dbfs:','/dbfs')).loc[:,:'$'].rename(mapper={'$':'STATUS'},axis=1,)
clms_in.columns = [re.sub('(^_|_$|-|:|/|\s)','_', x.rstrip()) for x in clms_in.columns]
for colm in clms_in.columns :
    clms_in[colm] = clms_in[colm].astype(str)
clms_in_spark = spark.createDataFrame(clms_in)


save_loc_claims = 'parsyl.prod_bronze.arm_claims_excel_source'
(clms_in_spark
 .write
 .format("delta")
 .mode('overwrite')
 .saveAsTable(save_loc_claims)
)

# COMMAND ----------

# MAGIC %md # Ingest Shipments into Bronze

# COMMAND ----------

assert in_files[-1] == 'dbfs:/FileStore/shared_uploads/pnormile@parsyl.com/arm_data/input_data/INFO_ARM_VESSEL_.csv'
arm_shipments = pd.read_csv(in_files[-1].replace('dbfs:','/dbfs'), encoding='UTF-8').iloc[:,:23]
arm_shipments.columns = [re.sub('(^_|_$|-|:|/|\s)','_', x.rstrip()) for x in arm_shipments.columns]
arm_shipments_spark = spark.createDataFrame(arm_shipments)

save_loc_shipments = 'parsyl.prod_bronze.arm_shipments_excel_source'

(arm_shipments_spark
 .write
 .format('delta')
 .mode('overwrite')
 .saveAsTable(save_loc_shipments)
)
