# Databricks notebook source
# MAGIC %run "./ingest_config"

# COMMAND ----------

files_under(base_dbfs_path)

# COMMAND ----------

parquet_base_path = base_dbfs_path.replace('/dbfs','dbfs:')
shipment_df = spark.read.parquet(parquet_base_path + '/carrier_agged_parquet_updt_may23')
shipment_ts = spark.read.parquet(base_dbfs_path + '/carrier_ts_with_new_mechheat_alarm')

# COMMAND ----------

shipment_df.display()

# COMMAND ----------

shipment_schema = sqlContext.sql('select * from dev_silver.shipment limit 50').schema
longest_name = max(map(len, shipment_schema.fieldNames()))
longest_type = 20


for fld in shipment_schema.fields :
    lenfld = len(fld.name)
    nspace = longest_name - lenfld + 1
    lentype = len(str(fld.dataType))
    nspace2 = longest_type - lentype + 1
    print(fld.name + ' '*nspace, str(fld.dataType) + ' '*nspace2, fld.nullable)

# COMMAND ----------

# MAGIC %md # Convert shipment DF to something with similar schema
# MAGIC
# MAGIC Also, from <a href="https://parsyl.koan.co/team/da0f4c41-49fe-43ec-9ca7-f91a64fb52b6/goals/f/goals/28fc8944-a70a-4a96-80c8-c6372674ae8c?inviteModal=false&view=nested&modal=&status=active&columns=leads%2CdueDate%2Cparent%2Cmetrics%2Cconfidence%2CcloseOutDetails&rosterModal=false"> OKR 4 </a>
# MAGIC
# MAGIC Shipments must have
# MAGIC - Accurate start & stop
# MAGIC - Origin & destination
# MAGIC - Commodity OR ideal temperature band
# MAGIC - A quality outcome indicator
# MAGIC - Mode of conveyance
# MAGIC
# MAGIC Quality outcome indicators include, but are not limited to
# MAGIC - Claim status
# MAGIC - Excursion status

# COMMAND ----------

# MAGIC %md # Save to bronze space

# COMMAND ----------

permanent_table_name = "parsyl.prod_bronze.carrier_agged_shipments"
shipment_df.write.format("delta").mode('overwrite').saveAsTable(permanent_table_name)

# COMMAND ----------

permanent_ts_name = "parsyl.prod_bronze.carrier_raw_ts"
shipment_ts.write.format("delta").mode('overwrite').saveAsTable(permanent_ts_name)
