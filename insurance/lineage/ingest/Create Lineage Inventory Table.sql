-- Databricks notebook source
-- MAGIC %python
-- MAGIC import datetime
-- MAGIC 
-- MAGIC if datetime.datetime.today().weekday() != 6:
-- MAGIC     dbutils.notebook.exit("Not running today")

-- COMMAND ----------

-- MAGIC %md # Notebook Inputs
-- MAGIC 
-- MAGIC - `Target Catalog`: Determines the catalog in which the dimension tables are found Enum of `parsyl`, `parsyl_dev`. Available in SQL as `parsyl.target_catalog`.

-- COMMAND ----------

-- MAGIC %scala
-- MAGIC dbutils.widgets.dropdown("Target Catalog","parsyl_dev",List("parsyl","parsyl_dev"))
-- MAGIC val target_catalog = dbutils.widgets.get("Target Catalog")
-- MAGIC spark.conf.set("parsyl.target_catalog", target_catalog)

-- COMMAND ----------

-- MAGIC %md # Constants
-- MAGIC 
-- MAGIC - `parsyl.target_schema` = `prod_silver`: This determines the schema in which the dimension tables are found. Available in SQL as `parsyl.target_schema`.

-- COMMAND ----------

-- MAGIC %scala
-- MAGIC val target_schema = "prod_silver"
-- MAGIC spark.conf.set("parsyl.target_schema", target_schema)

-- COMMAND ----------

-- MAGIC %md # Set Up Audit Metadata
-- MAGIC 
-- MAGIC This next step creates an audiit record associated with the current job and registers the following audit variables for us in SQL:
-- MAGIC 
-- MAGIC - `parsyl.audit_meta.audit_id`
-- MAGIC - `parsyl.audit_meta.load_ts`
-- MAGIC - `parsyl.audit_meta.source`

-- COMMAND ----------

-- MAGIC %scala
-- MAGIC val auditMeta = spark.sql("select xxhash64(rand()) as audit_id, now()::string as load_ts").head()
-- MAGIC val auditId = auditMeta.getLong(0)
-- MAGIC val loadTs = auditMeta.getString(1)
-- MAGIC val runCtx = dbutils.notebook.getContext()
-- MAGIC val userEmail = runCtx.userName.getOrElse("unknown@parsyl.com")
-- MAGIC val workspaceUrl = spark.conf.get("spark.databricks.workspaceUrl")
-- MAGIC val orgId = spark.conf.get("spark.databricks.clusterUsageTags.clusterOwnerOrgId")
-- MAGIC val sourceUrl = for {
-- MAGIC   jobId <- runCtx.jobId
-- MAGIC   runId <- runCtx.currentRunId
-- MAGIC } yield f"https://${workspaceUrl}/?o=${orgId}#job/${jobId}/run/${runId.toString}"
-- MAGIC val sourceUri = sourceUrl.getOrElse(f"mailto:${userEmail}")
-- MAGIC 
-- MAGIC spark.conf.set("parsyl.audit_meta.audit_id", auditId)
-- MAGIC spark.conf.set("parsyl.audit_meta.load_ts", loadTs)
-- MAGIC spark.conf.set("parsyl.audit_meta.source", sourceUri)

-- COMMAND ----------

insert into ${parsyl.target_catalog}.audit.etl_audit (audit_id, source, load_ts, loaded_by)
  select ${parsyl.audit_meta.audit_id}, '${parsyl.audit_meta.source}', '${parsyl.audit_meta.load_ts}'::timestamp, current_user()

-- COMMAND ----------

truncate table ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_inventory;

-- COMMAND ----------

with lineage_inventory as (
	select
	  xxhash64(inbound_order_detail_id, outbound_order_detail_id, item.item_id, pallet.pallet_transaction_id) as id
	  ,facility.id as facility_id
	  ,facility.name as facility_name
	  ,item.item_id
	  ,item.product_code
	  ,item.description as product_description
	  ,item.item_category_description
	  ,customer.customer_id
	  ,customer.customer_name
	  ,ultimate_parent_enterprise.ultimate_parent_enterprise_id as ultimate_parent_customer_enterprise_id
	  ,ultimate_parent_enterprise.ultimate_parent_enterprise_name as warehouse_customer_name
	  ,inbound.inbound_order_detail_id
	  ,case
	    when pallet.net_pallet_change >= 0 or pallet.transaction_status_description not in('Shipped Outbound', 'Received Inbound') then pallet.net_pallet_change
	  end as net_pallet_change
	  ,case
	    when pallet.net_case_quantity_change >= 0 or pallet.transaction_status_description not in('Shipped Outbound', 'Received Inbound') then pallet.net_case_quantity_change
	  end as net_case_quantity_change
	  ,pallet.pallet_transaction_id as pallet_id
	  ,pallet.pallet_transaction_datetime
	  ,pallet.transaction_status_description
	  ,case pallet.transaction_status_description
	    when 'Adjustment' then 'A'
	    when 'Shipped Outbound' then 'S'
	    when 'Expected Inbound' then 'X'
	    when 'Committed Outbound' then 'C'
	    when 'Received Inbound' then 'O'
	  end as transaction_status
	  ,inbound.received_datetime
	  ,inbound.purchase_order_number as inbound_purchase_order_number
	  ,origin.origin_code as origin_location_code
	  ,origin.origin_name as origin_location_name
	  ,origin.origin_address_line1
	  ,origin.origin_city
	  ,origin.origin_state
	  ,origin.origin_zip
	  ,inbound.average_temperature as avg_temperature
	  ,outbound.outbound_order_detail_id
	  ,outbound.shipped_datetime
	  ,outbound.sales_order_number as outbound_sales_order_number
	  ,destination.destination_code as destination_location_code
	  ,destination.destination_name as destination_location_name
	  ,destination.destination_address_line1
	  ,destination.destination_city
	  ,destination.destination_state
	  ,destination.destination_zip
	  -- only calculate dwell if it makes sense. there are some bogus dates in the dataset
	  ,case
	    when outbound.shipped_datetime >= inbound.received_datetime then datediff(to_date(shipped_datetime),to_date(received_datetime))
	  end as `dwell_time`
	  ,case
	    when outbound.is_dumped_order_indicator = 'Dumped' or destination.destination_is_dump_indicator = 'Dump' then 'Dumped'
	    else 'Not Dumped'
	  end as dumped
	  ,case
	    when
	      outbound.is_returned_order_indicator = 'Returned'
	      or inbound.is_returned_order_indicator = 'Returned'
	      or destination.destination_is_return_indicator = 'Return'
	    then 'Returned'
	    else 'Not Returned'
	  end as returned
	  ,coalesce(commodity.commodity, 'Unknown') as commodity
	  ,item.temperature_category as temp_category
	  ,min_recommended_temp
	  ,max_recommended_temp
	  ,case
	    when average_temperature > max_recommended_temp or average_temperature < min_recommended_temp then true
	    else false
	  end as excursion_flag
	from
	  parsyl_dev.prod_silver.lineage_inbound_order_details as inbound
	  inner join parsyl_dev.prod_silver.lineage_item as item on inbound.lineage_item_pk = item.lineage_item_pk
	  inner join parsyl.prod_silver.lineage_facility as facility on inbound.lineage_facility_id = facility.id
	  inner join parsyl_dev.prod_silver.lineage_origin as origin on inbound.lineage_origin_pk = origin.lineage_origin_pk
	  inner join parsyl_dev.prod_silver.lineage_ultimate_parent_enterprise as ultimate_parent_enterprise on inbound.lineage_ultimate_parent_enterprise_pk = ultimate_parent_enterprise.lineage_ultimate_parent_enterprise_pk
	  inner join parsyl_dev.prod_silver.lineage_customer as customer on inbound.lineage_customer_pk = customer.lineage_customer_pk
	  left outer join parsyl.prod_bronze.lineage_commodities as commodity
	    on inbound.lineage_commodities_key = commodity.lineage_commodities_key
	    and commodity.score > 0.60
	  left join parsyl_dev.prod_silver.lineage_pallet_transactions as pallet
	      on inbound.lineage_lot_pk = pallet.lineage_lot_pk
	      and inbound.lineage_facility_id = pallet.lineage_facility_id
	  left join parsyl_dev.prod_silver.lineage_outbound_order_details as outbound
	      on outbound.lineage_ods_outbound_order_id = pallet.lineage_ods_outbound_order_id
	      and outbound.lineage_facility_id = pallet.lineage_facility_id
	  left join parsyl_dev.prod_silver.lineage_destination as destination on outbound.lineage_destination_pk = destination.lineage_destination_pk
	  inner join lateral (
	    select
	      case
	        when commodity.commodity in ('meat', 'egg') and item.temperature_category = 'fresh' then 26.6
	        when commodity.commodity = 'dairy' and item.temperature_category = 'fresh' then 26.6
	        when commodity.commodity = 'dairy' and item.temperature_category in ('frozen', 'ultra cold') then -29
	        when commodity.commodity = 'seafood' and item.temperature_category = 'fresh' then 32
	        when commodity.commodity = 'produce' and item.temperature_category = 'fresh' then 30.2
	        when commodity.commodity = 'produce' and item.temperature_category = 'not refrigerated' then 41
	        when item.temperature_category = 'fresh' then 32
	      end as min_recommended_temp
	      ,case
	        when commodity.commodity in ('meat', 'egg') and item.temperature_category = 'fresh' then 41
	        when commodity.commodity in ('meat', 'egg') and item.temperature_category in ('frozen', 'ultra cold') then 32
	        when commodity.commodity = 'dairy' and item.temperature_category = 'fresh' then 44.6
	        when commodity.commodity = 'dairy' and item.temperature_category in ('frozen', 'ultra cold') then 1.4
	        when commodity.commodity = 'seafood' and item.temperature_category = 'fresh' then 41
	        when commodity.commodity = 'seafood' and item.temperature_category in ('frozen', 'ultra cold') then 1.4
	        when commodity.commodity in ('fruit','vegetable') and item.temperature_category = 'fresh' then 41
	        when commodity.commodity in ('fruit','vegetable') and item.temperature_category = 'not refrigerated' then 77
	        when item.temperature_category in ('frozen', 'ultra cold') then 32
	        when item.temperature_category = 'fresh' then 41
	      end as max_recommended_temp
	  )
)

,grouped as (
  select
    xxhash64(inbound_order_detail_id, outbound_order_detail_id, item_id) as id
    ,facility_id
    ,facility_name
    ,item_id
    ,product_code
    ,product_description
    ,item_category_description
    ,customer_id
    ,customer_name
    ,ultimate_parent_customer_enterprise_id
    ,warehouse_customer_name
    ,inbound_order_detail_id
    ,received_datetime
    ,inbound_purchase_order_number
    ,origin_location_code
    ,origin_location_name
    ,origin_address_line1
    ,origin_city
    ,origin_state
    ,origin_zip
    ,avg_temperature
    ,outbound_order_detail_id
    ,shipped_datetime
    ,outbound_sales_order_number
    ,destination_location_code
    ,destination_location_name
    ,destination_address_line1
    ,destination_city
    ,destination_state
    ,destination_zip
    ,dwell_time
    ,temp_category
    ,dumped
    ,returned
    ,commodity
    ,min_recommended_temp
    ,max_recommended_temp
    ,excursion_flag
    ,sum(net_case_quantity_change) as quantity
  from
    lineage_inventory
  where
    -- limit to shipped orders to avoid double counting inbound and outbound cases
    transaction_status = 'S'
  group by
    facility_id
    ,facility_name
    ,item_id
    ,product_code
    ,product_description
    ,item_category_description
    ,customer_id
    ,customer_name
    ,ultimate_parent_customer_enterprise_id
    ,warehouse_customer_name
    ,inbound_order_detail_id
    ,received_datetime
    ,inbound_purchase_order_number
    ,origin_location_code
    ,origin_location_name
    ,origin_address_line1
    ,origin_city
    ,origin_state
    ,origin_zip
    ,avg_temperature
    ,outbound_order_detail_id
    ,shipped_datetime
    ,outbound_sales_order_number
    ,destination_location_code
    ,destination_location_name
    ,destination_address_line1
    ,destination_city
    ,destination_state
    ,destination_zip
    ,dwell_time
    ,temp_category
    ,dumped
    ,returned
    ,commodity
    ,min_recommended_temp
    ,max_recommended_temp
    ,excursion_flag
)

,audit_meta as (
  select
    *
    ,${parsyl.audit_meta.audit_id} as audit_id
    ,'${parsyl.audit_meta.load_ts}'::timestamp as load_ts
  from
    grouped
)

insert into ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_inventory (
  `id`
  ,facility_id
  ,facility_name
  ,item_id
  ,product_code
  ,product_description
  ,item_category_description
  ,customer_id
  ,customer_name
  ,ultimate_parent_customer_enterprise_id
  ,warehouse_customer_name
  ,inbound_order_detail_id
  ,received_datetime
  ,inbound_purchase_order_number
  ,origin_location_code
  ,origin_location_name
  ,origin_address_line1
  ,origin_city
  ,origin_state
  ,origin_zip
  ,avg_temperature
  ,outbound_order_detail_id
  ,shipped_datetime
  ,outbound_sales_order_number
  ,destination_location_code
  ,destination_location_name
  ,destination_address_line1
  ,destination_city
  ,destination_state
  ,destination_zip
  ,dwell_time
  ,temp_category
  ,dumped
  ,returned
  ,commodity
  ,min_recommended_temp
  ,max_recommended_temp
  ,excursion_flag
  ,quantity
  ,audit_id
  ,load_ts
)
select
  `id`
  ,facility_id
  ,facility_name
  ,item_id
  ,product_code
  ,product_description
  ,item_category_description
  ,customer_id
  ,customer_name
  ,ultimate_parent_customer_enterprise_id
  ,warehouse_customer_name
  ,inbound_order_detail_id
  ,received_datetime
  ,inbound_purchase_order_number
  ,origin_location_code
  ,origin_location_name
  ,origin_address_line1
  ,origin_city
  ,origin_state
  ,origin_zip
  ,avg_temperature
  ,outbound_order_detail_id
  ,shipped_datetime
  ,outbound_sales_order_number
  ,destination_location_code
  ,destination_location_name
  ,destination_address_line1
  ,destination_city
  ,destination_state
  ,destination_zip
  ,dwell_time
  ,temp_category
  ,dumped
  ,returned
  ,commodity
  ,min_recommended_temp
  ,max_recommended_temp
  ,excursion_flag
  ,quantity
  ,audit_id
  ,load_ts
from audit_meta

-- COMMAND ----------

optimize ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_inventory
zorder by (received_datetime)
