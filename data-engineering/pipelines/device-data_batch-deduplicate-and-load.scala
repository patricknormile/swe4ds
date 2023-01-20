// Databricks notebook source
val catalog = "parsyl"
val schema = "prod_bronze"
val stagingTable = "device_data_staging"
val targetTable = "device_data"

// COMMAND ----------

spark.sql(s"truncate table $catalog.$schema.$stagingTable")

// COMMAND ----------

val versionString = spark.conf.get("spark.databricks.delta.lastCommitVersionInSession")
val truncateVersion = if (versionString == null) 0 else versionString.toInt

if (truncateVersion <= 1) {
  dbutils.notebook.exit("""{"status":"Already at initial version"}""")
}

// COMMAND ----------

import org.apache.spark.sql.functions._

val snapshot = spark.sql(s"select * from $catalog.$schema.$stagingTable version as of ${truncateVersion-1}")
val snapshotRecordCount = snapshot.count()

if (snapshotRecordCount == 0) {
  dbutils.notebook.exit("""{"status":"No new data"}""")
}

val deduplicated = snapshot.dropDuplicates("pk")

// COMMAND ----------

val partitions = deduplicated.select($"year_month").distinct
val partitionSpec = "(" + partitions.collect.map(row => "\"" + row.getString(0) + "\"").mkString(",") + ")"

// COMMAND ----------

import io.delta.tables._

val target = DeltaTable.forName(spark, s"$catalog.$schema.$targetTable")

def getTargetRecordCount(): Long = spark.sql(s"select count(*) from $catalog.$schema.$targetTable").head().getLong(0)

val prevRecordCount = getTargetRecordCount()

// Merge distinct values from the deduplicated dataframe into the relevant partitions
// of the target table.
target
  .as("target")
  .merge(
    deduplicated.as("staging"),
    s"target.year_month in $partitionSpec and target.pk = staging.pk")
  .whenNotMatched()
  .insertAll()
  .execute()

val insertedRecordCount = getTargetRecordCount() - prevRecordCount
val duplicateRecordCount = snapshotRecordCount - insertedRecordCount

// COMMAND ----------

spark.sql(s"optimize $catalog.$schema.$stagingTable")
spark.sql(s"vacuum $catalog.$schema.$stagingTable retain 168 hours")

// COMMAND ----------

// TODO: Write these into a job status table from which we can create a dashboard.
dbutils.notebook.exit(s"""{"status":"Done","insertedRecordCount":$insertedRecordCount,"duplicateRecordCount":$duplicateRecordCount}""")
