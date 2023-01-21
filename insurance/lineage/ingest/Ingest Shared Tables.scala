// Databricks notebook source
import net.snowflake.spark.snowflake.Utils.SNOWFLAKE_SOURCE_NAME

import io.delta.tables._

spark.conf.set("spark.databricks.delta.schema.autoMerge.enabled", true)

// COMMAND ----------

case class TableDef(src: String, dest: String, pkeyCol: Option[String], timestampCol: Option[String])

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

val destCatalog = "parsyl"
val destSchema = "prod_bronze"
val tables = List(
  TableDef(
    "INBOUND_ORDER_DETAILS",
    "lineage_inbound_order_details",
    Some("INBOUND_ORDER_DETAIL_ID"),
    Some("ADS_LAST_UPDATED_DATETIME_UTC")
  ),
  TableDef(
    "ITEM",
    "lineage_item",
    Some("ITEM_ID"),
    Some("ADS_LAST_UPDATED_DATETIME_UTC")
  ),
  TableDef(
    "OUTBOUND_ORDER_DETAILS",
    "lineage_outbound_order_details",
    Some("OUTBOUND_ORDER_DETAIL_ID"),
    Some("ADS_LAST_UPDATED_DATETIME_UTC")
  ),

  TableDef(
    "CODELKUP",
    "lineage_code_lookup",
    None,
    None
  ),

  TableDef(
    "PALLET_TRANSACTIONS",
    "lineage_pallet_transactions",
    Some("ID"),
    Some("PALLET_TRANSACTION_DATETIME"),
  )
)

// COMMAND ----------

val tableOpts: List[String] = "all" :: (for (tblDef <- tables) yield tblDef.dest)

dbutils.widgets.dropdown("incremental", "Yes", List("Yes", "No"))
dbutils.widgets.multiselect("tables", "all", tableOpts)
val isIncremental = dbutils.widgets.get("incremental") == "Yes"
val selectedTables = dbutils.widgets.get("tables").split(",")

// COMMAND ----------

def importTable(tbl: TableDef, isIncremental: Boolean): Unit = {
  val destTbl = f"`$destCatalog`.`$destSchema`.`${tbl.dest}`"

  println(f"Loading ${tbl.src} to ${destTbl}")
  var rd = spark.read
    .format(SNOWFLAKE_SOURCE_NAME)
    .options(sfOptions)
  rd = if (isIncremental && tbl.timestampCol.isDefined) {
    val timestampCol = tbl.timestampCol.getOrElse("INVALID")
    val maxTs = spark.sql(f"select max(${timestampCol})::string from ${destTbl}")
      .head
      .getString(0)
    rd.option("query", f"select * from ${tbl.src} where ${timestampCol} > '$maxTs'")
  } else {
    rd.option("dbtable", tbl.src)
  }

  var df = rd.load()
  tbl.pkeyCol.foreach(pkeyCol => {
    println(f"\tDeduplicating on column ${pkeyCol}")
    val initialCount = df.count()
    df = df.dropDuplicates(pkeyCol)
    val duplicates = initialCount - df.count()
    println(f"\t\tRemoved ${duplicates} duplicates")
  })

  println(f"\tFinished reading ${tbl.src}. Starting load into $destTbl.")

  if (isIncremental && tbl.pkeyCol.isDefined) {
    val pkeyCol = tbl.pkeyCol.getOrElse("INVALID")
    val target = DeltaTable.forName(spark, destTbl)
    target
      .as("target")
      .merge(
        df.as("staging"),
        s"target.`${pkeyCol}` = staging.`${pkeyCol}`")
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

val runTables: List[TableDef] = if (selectedTables.contains("all"))
  tables
else
  for (tblName <- selectedTables.toList)
    yield tables.find(tbl => {tbl.dest == tblName}).getOrElse(TableDef("INVALID", "INVALID", None, None))

for (t <- runTables) {
  importTable(t, isIncremental)
}
