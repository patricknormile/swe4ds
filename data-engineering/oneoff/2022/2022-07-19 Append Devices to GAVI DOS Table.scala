// Databricks notebook source
// MAGIC %md
// MAGIC Load the uploaded CSV into a dataframe.

// COMMAND ----------

val newDevicesDf = spark.read
  .format("csv")
  .option("header", "true")
  .load("dbfs:/FileStore/shared_uploads/ameredith@parsyl.com/frigga_devices.csv")
display(newDevicesDf)

// COMMAND ----------

// MAGIC %md
// MAGIC Ensure that the schema of the target table matches.

// COMMAND ----------

// MAGIC %sql
// MAGIC select * from prod_bronze.gavi_dos_device limit 10;

// COMMAND ----------

// MAGIC %md
// MAGIC Get the current row count so that we can validate that the correct number of new records are inserted.

// COMMAND ----------

// MAGIC %sql
// MAGIC select count(*) from prod_bronze.gavi_dos_device;

// COMMAND ----------

newDevicesDf.count()

// COMMAND ----------

// MAGIC %md
// MAGIC Append the dataframe onto the table.

// COMMAND ----------

newDevicesDf.write.mode("append").insertInto("prod_bronze.gavi_dos_device")

// COMMAND ----------

// MAGIC %sql
// MAGIC select count(*) from prod_bronze.gavi_dos_device;
