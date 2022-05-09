// Databricks notebook source
// MAGIC %md
// MAGIC # Table Clean-Up
// MAGIC 
// MAGIC This notebook runs a `VACUUM` and/or `OPTIMIZE` command on the tables that receive updates/deleted at least somewhat frequently.
// MAGIC 
// MAGIC ---
// MAGIC 
// MAGIC **NOTE:**
// MAGIC 
// MAGIC _Vacuuming a delta table entails losing the ability to execute time travel queries that go back further than the retention period allows._

// COMMAND ----------

case class Optimize (
  enabled: Boolean,
  zorder: Option[String],
)

case object Optimize {
  def apply(): Optimize = Optimize(true, None)
  
  def apply(enabled: Boolean): Optimize = Optimize(enabled, None)
  
  def apply(zorder: String): Optimize = Optimize(true, Some(zorder))
}

case class Vacuum (
  enabled: Boolean,
  retainHours: Option[Integer],
)

case object Vacuum {
  def apply(): Vacuum = Vacuum(true, None)
  
  def apply(enabled: Boolean): Vacuum = Vacuum(enabled, None)
  
  def apply(retainHours: Integer): Vacuum = Vacuum(true, Some(retainHours))
}

case class Cleanup (
  schema: String,
  table: String,
  optimize: Optimize,
  vacuum: Vacuum,
)

val noOptimize = Optimize(false)
val noVacuum = Vacuum(false)

// COMMAND ----------

val cleanUpSteps = List(
  Cleanup("prod_bronze", "device_data", Optimize("device_id"), noVacuum),
  Cleanup("prod_bronze", "action__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "action_cause__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "action_resolution__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "company__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "company_stakeholder__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "company_user__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "company_waypoint__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "container__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "device__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "device_batch__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "device_container__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "device_id_pool__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "device_info__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "device_ping__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "device_provision_history__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "device_upload__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "gateway__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "gateway_ping__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "group__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "group_type__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "hierarchy_level__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "humidity_excursion__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "insurance_policy__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "insured_value__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "light_excursion__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "make__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "model__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "monitoring_interval__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "monitoring_interval_shipment__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "product_profile__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "product_profile_template__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "receiver_supplier__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "role__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "segment__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "shipment__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "shipment_device__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "shipment_history__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "shipment_segment__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "shipment_stakeholder__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "temperature_excursion__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "thirdparty_device__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "user__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "user_role__history", Optimize(), noVacuum),
  Cleanup("prod_bronze", "waypoint__history", Optimize(), noVacuum)
)

// COMMAND ----------

import io.delta.tables._

for (step <- cleanUpSteps) {
  step.optimize match {
    case Optimize(true, Some(column)) =>
      spark.sql(s"optimize ${step.schema}.${step.table} zorder by ($column)")
    case Optimize(true, None) =>
      spark.sql(s"optimize ${step.schema}.${step.table}")
    case _ => {}
  }
  
  step.vacuum match {
    case Vacuum(true, Some(hours)) =>
      spark.sql(s"vacuum ${step.schema}.${step.table} retain $hours hours")
    case Vacuum(true, None) =>
      spark.sql(s"vacuum ${step.schema}.${step.table}")
    case _ => {}
  }
}

// COMMAND ----------


