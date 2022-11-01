// Databricks notebook source
val df = spark.read.table("prod_bronze.device_data")

val deduplicated = df.dropDuplicates("pk")

deduplicated.write.format("delta")
  .mode("overwrite")
  .partitionBy("year_month")
  .saveAsTable("prod_bronze.device_data")

// COMMAND ----------

// MAGIC %sql
// MAGIC optimize prod_bronze.device_data
