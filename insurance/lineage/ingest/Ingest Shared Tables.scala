// Databricks notebook source
dbutils.widgets.dropdown("incremental", "Yes", List("Yes", "No"))
val isIncremental = dbutils.widgets.get("incremental") == "Yes"

// COMMAND ----------

import net.snowflake.spark.snowflake.Utils.SNOWFLAKE_SOURCE_NAME

import io.delta.tables._

// COMMAND ----------

case class TableDef(src: String, dest: String, pkeyCol: String, timestampCol: String)

// COMMAND ----------

val user = dbutils.secrets.get("lineage", "snowflake_user")
val password = dbutils.secrets.get("lineage", "snowflake_password")
val sfOptions = Map(
  "sfURL" -> "lineagelogistics-external.snowflakecomputing.com",
  "sfUser" -> user,
  "sfPassword" -> password,
  "sfDatabase" -> "SHARE_PARSYL",
  "sfSchema" -> "PARSYL",
  "sfWarehouse" -> "PARSYL_WH",
)

val destSchema = "prod_bronze"
val tables = List(
  TableDef(
    "INBOUND_ORDER_DETAILS",
    "lineage_inbound_order_details",
    "INBOUND_ORDER_DETAIL_ID",
    "ADS_LAST_UPDATED_DATETIME_UTC"
  ),
  TableDef(
    "ITEM",
    "lineage_item",
    "ITEM_ID",
    "ADS_LAST_UPDATED_DATETIME_UTC"
  ),
  TableDef(
    "OUTBOUND_ORDER_DETAILS",
    "lineage_outbound_order_details",
    "OUTBOUND_ORDER_DETAIL_ID",
    "ADS_LAST_UPDATED_DATETIME_UTC"
  ),
)

// COMMAND ----------

def importTable(tbl: TableDef, isIncremental: Boolean): Unit = {
  println(f"Loading ${tbl.src} to ${tbl.dest}")
  var rd = spark.read
    .format(SNOWFLAKE_SOURCE_NAME)
    .options(sfOptions)
  rd = if (isIncremental) {
    val maxTs = spark.sql(f"select max(${tbl.timestampCol})::string from $destSchema.${tbl.dest}")
      .head
      .getString(0)
    rd.option("query", f"select * from ${tbl.src} where ${tbl.timestampCol} > '$maxTs'")
  } else {
    rd.option("dbtable", tbl.src)
  }
  val df = rd.load()
  
  val destTbl = f"`$destSchema`.`${tbl.dest}`"
  println(f"\tFinished reading ${tbl.src}. Starting load into $destTbl.")
  
  if (isIncremental) {
    val target = DeltaTable.forName(spark, destTbl)
    target
      .as("target")
      .merge(
        df.as("staging"),
        s"target.`${tbl.pkeyCol}` = staging.`${tbl.pkeyCol}`")
      .whenMatched
      .updateAll
      .whenNotMatched
      .insertAll
      .execute
  } else {
    df.write
      .mode("overwrite")
      .saveAsTable(destTbl)
  }  
  println(f"\tCompleted load into $destTbl")
}

// COMMAND ----------

for (t <- tables) {
  importTable(t, isIncremental)
}
