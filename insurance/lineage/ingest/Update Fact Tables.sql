-- Databricks notebook source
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

-- MAGIC %md ## Update `lineage_inbound_order_details`

-- COMMAND ----------

with source as (
  select * from parsyl.prod_bronze.lineage_inbound_order_details
)

,latest_changes as (
  select
    *
  from
    source
  where
    ADS_LAST_UPDATED_DATETIME_UTC > (
      select
        coalesce(max(ads_last_updated_datetime_utc), 0::timestamp)
      from
        ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_inbound_order_details
    )
)

,renamed as (
  select
    INBOUND_ORDER_DETAIL_ID as inbound_order_detail_id
    ,FACILITY_ID::bigint as lineage_facility_id
    ,xxhash64(CUSTOMER_ID) AS lineage_customer_pk
    ,li.lineage_item_pk
    ,li.lineage_commodities_key
    ,case
      when LOT_ID is null then 0
      else xxhash64(LOT_ID)
    end as lineage_lot_pk
    ,xxhash64(ULTIMATE_PARENT_CUSTOMER_ENTERPRISE_ID::bigint) as lineage_ultimate_parent_enterprise_pk
    ,xxhash64(
      'NO BUSINESS ID',
      xxhash64(ORIGIN_LOCATION_CODE, ORIGIN_LOCATION_NAME, ORIGIN_ADDRESS_LINE1, ORIGIN_ADDRESS_LINE2, ORIGIN_ADDRESS_LINE3, ORIGIN_CITY, ORIGIN_STATE, ORIGIN_COUNTRY, ORIGIN_ZIP, ORIGIN_EMAIL, ORIGIN_PHONE, ORIGIN_FAX)
    ) as lineage_origin_pk
    ,ODS_INBOUND_ORDER_ID as lineage_ods_inbound_order_id
    ,PURCHASE_ORDER_NUMBER as purchase_order_number
    ,try_cast(AVERAGE_TEMPERATURE as float) as average_temperature
    ,try_cast(FRONT_TEMPERATURE as float) as front_temperature
    ,try_cast(MIDDLE_TEMPERATURE as float) as middle_temperature
    ,try_cast(BACK_TEMPERATURE as float) as back_temperature
    ,RECEIVED_DATETIME as received_datetime
    ,latest_changes.ADS_LAST_UPDATED_DATETIME_UTC as ads_last_updated_datetime_utc
  from
    latest_changes
	inner join parsyl_dev.prod_silver.lineage_item as li
		on latest_changes.ITEM_ID = li.item_id
		and latest_changes.ADS_LAST_UPDATED_DATETIME_UTC >= li.valid_from
		and latest_changes.ADS_LAST_UPDATED_DATETIME_UTC < li.valid_until
)

,calculated as (
  select
    renamed.* except(average_temperature, front_temperature, middle_temperature, back_temperature)
    ,case
      when lower(purchase_order_number) like '%return%' then 'Returned'
      else 'Not Returned'
    end as is_returned_order_indicator
    ,try_divide(
      cleaned.front.temp + cleaned.back.temp + cleaned.middle.temp + cleaned.average.temp,
      cleaned.front.fill + cleaned.back.fill + cleaned.middle.fill + cleaned.average.fill
    ) as average_temperature
  from
    renamed
    inner join lateral (
      select
        case when average_temperature is null then 0 else 1 end as average
        ,case when front_temperature is null then 0 else 1 end as front
        ,case when middle_temperature is null then 0 else 1 end as middle
        ,case when back_temperature is null then 0 else 1 end as back
    ) as f
    inner join lateral (
      select
        coalesce(average_temperature, 0) as average
        ,coalesce(front_temperature, 0) as front
        ,coalesce(middle_temperature, 0) as middle
        ,coalesce(back_temperature, 0) as back
    ) as t
    inner join lateral (
      select
        try_divide(
          t.front + t.middle + t.back,
          f.front + f.middle + f.back
        ) as front_middle_back
        ,try_divide(
          t.front + t.back + t.average,
          f.front + f.back + f.average
        ) as front_back_average
        ,try_divide(
          t.front + f.middle + t.average,
          f.front + f.middle + f.average
        ) as front_middle_average
        ,try_divide(
          t.average + f.middle + t.back,
          f.average + f.middle + f.back
        ) as average_middle_back
    ) as averages
    inner join lateral (
      select
        case
          when abs(average_temperature) <= 3*abs(averages.front_middle_back) or abs(average_temperature) <= 200 then named_struct(
            'temp', t.average,
            'fill', f.average
          )
          else named_struct(
            'temp', 0,
            'fill', 0
          )
        end as average
        ,case
          when abs(middle_temperature) <= 3*abs(averages.front_back_average) or abs(middle_temperature) <= 200 then named_struct(
            'temp', t.middle,
            'fill', f.middle
          )
          else named_struct(
            'temp', 0,
            'fill', 0
          )
        end as middle
        ,case
          when abs(back_temperature) <= 3*abs(averages.front_middle_average) or abs(back_temperature) <= 200 then named_struct(
            'temp', t.back,
            'fill', f.back
          )
          else named_struct(
            'temp', 0,
            'fill', 0
          )
        end as back
        ,case
          when abs(front_temperature) <= 3*abs(averages.average_middle_back) or abs(front_temperature) <= 200 then named_struct(
            'temp', t.front,
            'fill', f.front
          )
          else named_struct(
            'temp', 0,
            'fill', 0
          )
        end as front
    ) as cleaned
)

,hash_keys as (
  select
    *
    ,xxhash64(inbound_order_detail_id) as lineage_inbound_order_details_pk
  from
    calculated
)

,audit_meta as (
  select
    *
    ,${parsyl.audit_meta.audit_id} as audit_id
    ,'${parsyl.audit_meta.load_ts}'::timestamp as load_ts
    ,'${parsyl.audit_meta.load_ts}'::timestamp as last_updated_ts
  from
    hash_keys
)

,new_rows as (
  select
    *
  from
    audit_meta as updates
  where
    not exists (
      select 1
      from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_inbound_order_details as existing
      where
        updates.inbound_order_detail_id = existing.inbound_order_detail_id
        and (
          existing.received_datetime is null
          or existing.received_datetime >= (select min(received_datetime) from audit_meta)
        )
    )
)

,updated_rows as (
  select
    *
  from
    audit_meta as updates
    where exists (
      select 1
      from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_inbound_order_details as existing
      where
        updates.inbound_order_detail_id = existing.inbound_order_detail_id
        and (
          existing.received_datetime is null
          or existing.received_datetime >= (select min(received_datetime) from audit_meta)
        )
    )
)

merge
  into ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_inbound_order_details as dst
  using (
    select
      *,
      null as merge_key
    from
      new_rows
    union all
    select
      *,
      inbound_order_detail_id as merge_key
    from
      updated_rows
  ) as src
  on dst.inbound_order_detail_id = src.merge_key
  
  when matched then update set
    lineage_facility_id = src.lineage_facility_id
    ,lineage_customer_pk = src.lineage_customer_pk
    ,lineage_item_pk = src.lineage_item_pk
    ,lineage_commodities_key = src.lineage_commodities_key
    ,lineage_lot_pk = src.lineage_lot_pk
    ,lineage_ultimate_parent_enterprise_pk = src.lineage_ultimate_parent_enterprise_pk
    ,lineage_origin_pk = src.lineage_origin_pk
    ,lineage_ods_inbound_order_id = src.lineage_ods_inbound_order_id
    ,purchase_order_number = src.purchase_order_number
    ,is_returned_order_indicator = src.is_returned_order_indicator
    ,average_temperature = src.average_temperature
    ,received_datetime = src.received_datetime
    ,ads_last_updated_datetime_utc = src.ads_last_updated_datetime_utc
    ,audit_id = src.audit_id
    ,last_updated_ts = src.last_updated_ts
  when not matched then insert (
    lineage_inbound_order_details_pk
    ,inbound_order_detail_id
    ,lineage_facility_id
    ,lineage_customer_pk
    ,lineage_item_pk
    ,lineage_commodities_key
    ,lineage_lot_pk
    ,lineage_ultimate_parent_enterprise_pk
    ,lineage_origin_pk
    ,lineage_ods_inbound_order_id
    ,purchase_order_number
    ,is_returned_order_indicator
    ,average_temperature
    ,received_datetime
    ,ads_last_updated_datetime_utc
    ,audit_id
    ,load_ts
    ,last_updated_ts
  ) values (
    src.lineage_inbound_order_details_pk
    ,src.inbound_order_detail_id
    ,src.lineage_facility_id
    ,src.lineage_customer_pk
    ,src.lineage_item_pk
    ,src.lineage_commodities_key
    ,src.lineage_lot_pk
    ,src.lineage_ultimate_parent_enterprise_pk
    ,src.lineage_origin_pk
    ,src.lineage_ods_inbound_order_id
    ,src.purchase_order_number
    ,src.is_returned_order_indicator
    ,src.average_temperature
    ,src.received_datetime
    ,src.ads_last_updated_datetime_utc
    ,src.audit_id
    ,src.load_ts
    ,src.last_updated_ts
  )

-- COMMAND ----------

-- MAGIC %md ## Update `lineage_outbound_order_details`

-- COMMAND ----------

with source as (
  select * from parsyl.prod_bronze.lineage_outbound_order_details
)

,latest_changes as (
  select
    *
  from
    source
  where
    ADS_LAST_UPDATED_DATETIME_UTC > (
      select
        coalesce(max(ads_last_updated_datetime_utc), 0::timestamp)
      from
        ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_outbound_order_details
    )
)

,renamed as (
  select
    OUTBOUND_ORDER_DETAIL_ID as outbound_order_detail_id
    ,FACILITY_ID::bigint as lineage_facility_id
    ,xxhash64(CUSTOMER_ID) AS lineage_customer_pk
    ,li.lineage_item_pk
    ,li.lineage_commodities_key
    ,xxhash64(ULTIMATE_PARENT_CUSTOMER_ENTERPRISE_ID::bigint) as lineage_ultimate_parent_enterprise_pk
    ,xxhash64(
      'NO BUSINESS ID',
      xxhash64(DESTINATION_LOCATION_CODE, DESTINATION_LOCATION_NAME, DESTINATION_ADDRESS_LINE1, DESTINATION_ADDRESS_LINE2, DESTINATION_ADDRESS_LINE3, DESTINATION_CITY, DESTINATION_STATE, DESTINATION_COUNTRY, DESTINATION_ZIP, DESTINATION_EMAIL, DESTINATION_PHONE, DESTINATION_FAX)
    ) as lineage_destination_pk
    ,ODS_OUTBOUND_ORDER_ID as lineage_ods_outbound_order_id
    ,SALES_ORDER_NUMBER as sales_order_number
    ,SHIPPED_DATETIME as shipped_datetime
    ,latest_changes.ADS_LAST_UPDATED_DATETIME_UTC as ads_last_updated_datetime_utc
  from
    latest_changes
	inner join parsyl_dev.prod_silver.lineage_item as li
		on latest_changes.ITEM_ID = li.item_id
		and latest_changes.ADS_LAST_UPDATED_DATETIME_UTC >= li.valid_from
		and latest_changes.ADS_LAST_UPDATED_DATETIME_UTC < li.valid_until
)

,calculated as (
  select
    *
    ,case
      when
        lower(sales_order_number) like '%dump%'
        or lower(sales_order_number) like '%destroy%'
      then 'Dumped'
      else 'Not Dumped'
    end as is_dumped_order_indicator
    ,case
      when lower(sales_order_number) like '%return%' then 'Returned'
      else 'Not Returned'
    end as is_returned_order_indicator
  from
    renamed
)

,hash_keys as (
  select
    *
    ,xxhash64(outbound_order_detail_id) as lineage_outbound_order_details_pk
  from
    calculated
)

,audit_meta as (
  select
    *
    ,${parsyl.audit_meta.audit_id} as audit_id
    ,'${parsyl.audit_meta.load_ts}'::timestamp as load_ts
    ,'${parsyl.audit_meta.load_ts}'::timestamp as last_updated_ts
  from
    hash_keys
)

,new_rows as (
  select
    *
  from
    audit_meta as updates
  where
    not exists (
      select 1
      from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_outbound_order_details as existing
      where
        updates.outbound_order_detail_id = existing.outbound_order_detail_id
        and (
          existing.shipped_datetime is null
          or existing.shipped_datetime >= (select min(shipped_datetime) from audit_meta)
        )
    )
)

,updated_rows as (
  select
    *
  from
    audit_meta as updates
    where exists (
      select 1
      from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_outbound_order_details as existing
      where
        updates.outbound_order_detail_id = existing.outbound_order_detail_id
        and (
          existing.shipped_datetime is null
          or existing.shipped_datetime >= (select min(shipped_datetime) from audit_meta)
        )
    )
)

merge
  into ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_outbound_order_details as dst
  using (
    select
      *,
      null as merge_key
    from
      new_rows
    union all
    select
      *,
      outbound_order_detail_id as merge_key
    from
      updated_rows
  ) as src
  on dst.outbound_order_detail_id = src.merge_key
  
  when matched then update set
    lineage_facility_id = src.lineage_facility_id
    ,lineage_customer_pk = src.lineage_customer_pk
    ,lineage_item_pk = src.lineage_item_pk
    ,lineage_commodities_key = src.lineage_commodities_key
    ,lineage_ultimate_parent_enterprise_pk = src.lineage_ultimate_parent_enterprise_pk
    ,lineage_destination_pk = src.lineage_destination_pk
    ,lineage_ods_outbound_order_id = src.lineage_ods_outbound_order_id
    ,sales_order_number = src.sales_order_number
    ,is_dumped_order_indicator = src.is_dumped_order_indicator
    ,is_returned_order_indicator = src.is_returned_order_indicator
    ,shipped_datetime = src.shipped_datetime
    ,ads_last_updated_datetime_utc = src.ads_last_updated_datetime_utc
    ,audit_id = src.audit_id
    ,last_updated_ts = src.last_updated_ts
  when not matched then insert (
    lineage_outbound_order_details_pk
    ,outbound_order_detail_id
    ,lineage_facility_id
    ,lineage_customer_pk
    ,lineage_item_pk
    ,lineage_commodities_key
    ,lineage_ultimate_parent_enterprise_pk
    ,lineage_destination_pk
    ,lineage_ods_outbound_order_id
    ,sales_order_number
    ,is_dumped_order_indicator
    ,is_returned_order_indicator
    ,shipped_datetime
    ,ads_last_updated_datetime_utc
    ,audit_id
    ,load_ts
    ,last_updated_ts
  ) values (
    src.lineage_outbound_order_details_pk
    ,src.outbound_order_detail_id
    ,src.lineage_facility_id
    ,src.lineage_customer_pk
    ,src.lineage_item_pk
    ,src.lineage_commodities_key
    ,src.lineage_ultimate_parent_enterprise_pk
    ,src.lineage_destination_pk
    ,src.lineage_ods_outbound_order_id
    ,src.sales_order_number
    ,src.is_dumped_order_indicator
    ,src.is_returned_order_indicator
    ,src.shipped_datetime
    ,src.ads_last_updated_datetime_utc
    ,src.audit_id
    ,src.load_ts
    ,src.last_updated_ts
  )

-- COMMAND ----------

-- MAGIC %md ## Update `lineage_pallet_transactions`

-- COMMAND ----------

with source as (
  select * from parsyl.prod_bronze.lineage_pallet_transactions
)

,latest_changes as (
  select
    *
  from
    source
  where
    PALLET_TRANSACTION_DATETIME > (
      select
        coalesce(max(pallet_transaction_datetime), 0::timestamp)
      from
        ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_pallet_transactions
    )
)

,renamed as (
  select
    `ID` as pallet_transaction_id
    ,FACILITY_ID::bigint as lineage_facility_id
    ,case
      when LOT_ID is null then 0
      else xxhash64(LOT_ID)
    end as lineage_lot_pk
    ,xxhash64(CUSTOMER_ID) AS lineage_customer_pk
    ,xxhash64(ULTIMATE_PARENT_CUSTOMER_ENTERPRISE_ID::bigint) as lineage_ultimate_parent_enterprise_pk
    ,ODS_OUTBOUND_ORDER_ID as lineage_ods_outbound_order_id
    ,OUTBOUND_ORDER_LINE_NUMBER as outbound_order_line_number
    ,COALESCE(TRANSACTION_STATUS_DESCRIPTION, 'Unknown') as transaction_status_description
    ,NET_PALLET_CHANGE::smallint as net_pallet_change
    ,NET_CASE_QUANTITY_CHANGE::smallint as net_case_quantity_change
    ,PALLET_TRANSACTION_DATETIME as pallet_transaction_datetime
  from
    latest_changes
)

,calculated as (
  select
    *
  from
    renamed
)

,hash_keys as (
  select
    *
    ,xxhash64(pallet_transaction_id) as lineage_pallet_transactions_pk
  from
    calculated
)

,audit_meta as (
  select
    *
    ,${parsyl.audit_meta.audit_id} as audit_id
    ,'${parsyl.audit_meta.load_ts}'::timestamp as load_ts
  from
    hash_keys
)

insert into ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_pallet_transactions (
  lineage_pallet_transactions_pk
  ,pallet_transaction_id
  ,lineage_facility_id
  ,lineage_customer_pk
  ,lineage_lot_pk
  ,lineage_ultimate_parent_enterprise_pk
  ,lineage_ods_outbound_order_id
  ,outbound_order_line_number
  ,transaction_status_description
  ,net_pallet_change
  ,net_case_quantity_change
  ,pallet_transaction_datetime
  ,audit_id
  ,load_ts
)
select
  lineage_pallet_transactions_pk
  ,pallet_transaction_id
  ,lineage_facility_id
  ,lineage_customer_pk
  ,lineage_lot_pk
  ,lineage_ultimate_parent_enterprise_pk
  ,lineage_ods_outbound_order_id
  ,outbound_order_line_number
  ,transaction_status_description
  ,net_pallet_change
  ,net_case_quantity_change
  ,pallet_transaction_datetime
  ,audit_id
  ,load_ts
from audit_meta
