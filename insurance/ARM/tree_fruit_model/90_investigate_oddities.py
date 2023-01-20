# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

from dbenv import public_url
def retrieve_files(client, claim) :
    """
    client + claim
    """
    base_path = public_dir('arm')
    path_out = os.path.join(base_path, f'client_{client}',f'siniestro_{claim}')
    dbpaths = dbutils.fs.ls(path_out.replace('/dbfs','dbfs:'))
    return [x.name for x in dbpaths]
# urls

def file_urls(client, claim) :
    files = retrieve_files(client,claim)
    return [public_url('arm',f"client_{client}",f"siniestro_{claim}",x).replace('%2B','+') for x in files]

clms_in = spark.read.format('delta').table('parsyl.prod_bronze.arm_claims_complete_cleaned')
ship_in = spark.read.format('delta').table('parsyl.prod_bronze.arm_shipments_excel_source_cleaned')

# COMMAND ----------

# MAGIC %md # Odd example 1

# COMMAND ----------

claim_ids = [2501,599,2500]
ship_ids = [13529]

clms_in.filter(col('claim_id').isin(claim_ids)).display()
ship_in.filter(col('ship_id').isin(ship_ids)).display()

# COMMAND ----------

ship_in.filter((col('VESSEL')=='POLAR COLOMBIA') & (col('Viaje')=='128N')).display()

# COMMAND ----------

file_urls(184,2805)

# COMMAND ----------

file_urls(184,2806)

# COMMAND ----------

file_urls(21,2699)
