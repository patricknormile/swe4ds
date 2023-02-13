-- Databricks notebook source
-- MAGIC %md # Notebook Inputs
-- MAGIC 
-- MAGIC - `Target Catalog`: Determines the catalog in which the dimension tables are found Enum of `parsyl`, `parsyl_dev`. Available in SQL as `parsyl.target_catalog`.

-- COMMAND ----------

-- MAGIC %python
-- MAGIC dbutils.widgets.dropdown('Target Catalog','parsyl_dev',['parsyl','parsyl_dev'])
-- MAGIC target_catalog = dbutils.widgets.get('Target Catalog')
-- MAGIC spark.conf.set('parsyl.target_catalog', target_catalog)

-- COMMAND ----------

-- MAGIC %md # Constants
-- MAGIC 
-- MAGIC - `parsyl.target_schema` = `prod_silver`: This determines the schema in which the dimension tables are found. Available in SQL as `parsyl.target_schema`.

-- COMMAND ----------

-- MAGIC %python
-- MAGIC target_schema = "prod_silver"
-- MAGIC spark.conf.set('parsyl.target_schema', target_schema)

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
-- MAGIC val sourceIdent = sourceUrl.getOrElse(f"mailto:${userEmail}")
-- MAGIC 
-- MAGIC spark.conf.set("parsyl.audit_meta.audit_id", auditId)
-- MAGIC spark.conf.set("parsyl.audit_meta.load_ts", loadTs)
-- MAGIC spark.conf.set("parsyl.audit_meta.source", sourceIdent)

-- COMMAND ----------

insert into ${parsyl.target_catalog}.audit.etl_audit (audit_id, source, load_ts, loaded_by)
  select ${parsyl.audit_meta.audit_id}, '${parsyl.audit_meta.source}', '${parsyl.audit_meta.load_ts}'::timestamp, current_user()

-- COMMAND ----------

-- MAGIC %md ## Update lineage_item
-- MAGIC 
-- MAGIC Update the `lineage_item` table as SCD Type 2.

-- COMMAND ----------

with source as (
  select * from parsyl.prod_bronze.lineage_item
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
        ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_item
    )
)

,renamed as (
  select
    ITEM_ID as item_id
    ,coalesce(FREIGHT_TYPE, 'Unknown') as freight_type
    ,coalesce(ROOM_TYPE, 'Unknown') as room_type
    ,coalesce(DESCRIPTION, 'No Description') as description
    ,coalesce(PRODUCT_CODE, 'Unknown') as product_code
    ,coalesce(UNIVERSAL_PRODUCT_CODE, 'Unknown') as universal_product_code
    ,SHELF_LIFE_DAYS::int as shelf_life_days
    ,SHELF_LIFE_ON_DELIVERY_DAYS::int as shelf_life_on_delivery_days
    ,ULTIMATE_PARENT_CUSTOMER_NAME as ultimate_parent_customer_name
    ,CUSTOMER_NAME as customer_name
    ,coalesce(ITEM_CATEGORY_DESCRIPTION, 'Unknown') as item_category_description
    ,coalesce(ITEM_CATEGORY, 'Unknown') as item_category
    ,case
      when IS_ODOR_SENSITIVE then 'Odor-Sensitive'
      else 'Not Odor-Sensitive'
     end as is_odor_sensitive_indicator
    ,case
      when IS_STACKABLE then 'Stackable'
      else 'Not Stackable'
     end as is_stackable_indicator
    ,case
      -- 'pounds' is the only uom in the data set as of 2023-02-06
      when WEIGHT_UOM = 'pounds' then NET_WEIGHT::float
    end as net_weight_lbs
    ,case
      when WEIGHT_UOM = 'pounds' then PACKAGE_TARE_WEIGHT::float
    end as package_tare_weight_lbs
    ,case
      -- 'inches' is the only uom in the data set as of 2023-02-06
      when CASE_DIMENSIONS_UOM = 'inches' then CASE_WIDTH::float
    end as case_width_inches
    ,case
      when CASE_DIMENSIONS_UOM = 'inches' then CASE_LENGTH::float
    end as case_length_inches
    ,case
      when CASE_DIMENSIONS_UOM = 'inches' then CASE_HEIGHT::float
    end as case_height_inches
    ,case
      -- 'fahrenheit' is the only uom in the data set as of 2023-02-06
      when TEMPERATURE_UOM = 'fahrenheit' then ((MIN_ACCEPTABLE_TEMPERATURE-32)*5/9)::float
      when TEMPERATURE_UOM = 'celsius' then MIN_ACCEPTABLE_TEMPERATURE::float
    end as min_acceptable_temperature_celsius
    ,case
      when TEMPERATURE_UOM = 'fahrenheit' then ((MAX_ACCEPTABLE_TEMPERATURE-32)*5/9)::float
      when TEMPERATURE_UOM = 'celsius' then MAX_ACCEPTABLE_TEMPERATURE::float
    end as max_acceptable_temperature_celsius
    ,ADS_LAST_UPDATED_DATETIME_UTC as ads_last_updated_datetime_utc
  from
    latest_changes
)

,calculated as (
  select
    renamed.*
    ,case
      when
        item_category_description = 'Unknown'
        or description = 'Unknown'
      then 0
      else xxhash64(item_category_description, description)
    end as lineage_commodities_key
    ,temps.temp_category as temperature_category
    ,temps.quantile_15_9 as temperature_quantile_15_9
    ,temps.quantile_50 as temperature_quantile_50
    ,temps.quantile_84_1 as temperature_quantile_84_1
  from
    renamed
    left outer join parsyl.prod_bronze.lineage_item_temperatures as temps using (item_id)
)

,content_hash as (
  select
    *
    ,xxhash64(freight_type, room_type, description, product_code, universal_product_code, is_odor_sensitive_indicator, is_stackable_indicator, shelf_life_days, shelf_life_on_delivery_days, ultimate_parent_customer_name, customer_name, item_category_description, item_category, net_weight_lbs, package_tare_weight_lbs, case_width_inches, case_length_inches, case_height_inches, min_acceptable_temperature_celsius, max_acceptable_temperature_celsius, temperature_category, temperature_quantile_15_9, temperature_quantile_50, temperature_quantile_84_1) as content_hash
  from
    calculated
)

,hash_keys as (
  select
    *
    ,xxhash64(item_id, content_hash) as lineage_item_pk
  from
    content_hash
)

,empty_key as (
  select
    lineage_item_pk
    ,item_id
    ,freight_type
    ,room_type
    ,description
    ,product_code
    ,universal_product_code
    ,shelf_life_days
    ,shelf_life_on_delivery_days
    ,ultimate_parent_customer_name
    ,customer_name
    ,item_category_description
    ,item_category
    ,is_odor_sensitive_indicator
    ,is_stackable_indicator
    ,net_weight_lbs
    ,package_tare_weight_lbs
    ,case_width_inches
    ,case_length_inches
    ,case_height_inches
    ,min_acceptable_temperature_celsius
    ,max_acceptable_temperature_celsius
    ,temperature_category
    ,temperature_quantile_15_9
    ,temperature_quantile_50
    ,temperature_quantile_84_1
    ,ads_last_updated_datetime_utc
    ,lineage_commodities_key
    ,content_hash
  from hash_keys
  
  union all
  
  select
    0 as lineage_item_pk
    ,'' as item_id
    ,'Unknown' as freight_type
    ,'Unknown' as room_type
    ,'Unknown' as description
    ,'Unknown' as product_code
    ,'Unknown' as universal_product_code
    ,null::int as shelf_life_days
    ,null::int as shelf_life_on_delivery_days
    ,'Unknown' as ultimate_parent_customer_name
    ,'Unknown' as customer_name
    ,'Unknown' as item_category_description
    ,'Unknown' as item_category
    ,'Unknown' as is_odor_sensitive_indicator
    ,'Unknown' as is_stackable_indicator
    ,null::float as net_weight_lbs
    ,null::float as package_tare_weight_lbs
    ,null::float as case_width_inches
    ,null::float as case_length_inches
    ,null::float as case_height_inches
    ,null::float as min_acceptable_temperature_celsius
    ,null::float as max_acceptable_temperature_celsius
    ,'Unknown' as temperature_category
    ,null::float as temperature_quantile_15_9
    ,null::float as temperature_quantile_50
    ,null::float as temperature_quantile_84_1
    ,0::timestamp as ads_last_updated_datetime_utc
    ,0 as lineage_commodities_key
    ,0 as content_hash
)

,audit_meta as (
  select
    *
    ,'9999-12-31'::timestamp as valid_until
    ,${parsyl.audit_meta.audit_id} as audit_id
    ,'${parsyl.audit_meta.load_ts}'::timestamp as load_ts
  from
    empty_key
)

,new_rows as (
  select
    *
    ,0::timestamp as valid_from 
  from
    audit_meta as updates
  where
    not exists (
      select 1
      from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_item as existing
      where
        updates.item_id = existing.item_id
    )
)

,updated_rows as (
  select
    *
    ,ads_last_updated_datetime_utc as valid_from
  from
    audit_meta as updates
    where exists (
      select 1
      from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_item as existing
      where
        updates.item_id = existing.item_id
        and updates.content_hash <> existing.content_hash
    )
)

-- Perform SCD Type 2 merge.
merge
  into ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_item as dst
  using (
    select
      *,
      null as merge_key
    from
      new_rows
    union all
    select
      *,
      item_id as merge_key
    from
      updated_rows
  ) as src
  on dst.item_id = src.merge_key
  
  when matched then update set
    valid_until = current_timestamp()
    
  when not matched then insert *


-- COMMAND ----------

-- MAGIC %md # Update `lineage_customer`
-- MAGIC 
-- MAGIC Updates the `lineage_customer` table as SCD Type 1

-- COMMAND ----------

with source as (
  select
    CUSTOMER_ID as customer_id
    ,CUSTOMER_NAME as customer_name
    ,ADS_LAST_UPDATED_DATETIME_UTC as last_updated_ts
  from
    parsyl.prod_bronze.lineage_item
  
  union all
  
  select
    CUSTOMER_ID as customer_id
    ,CUSTOMER_NAME as customer_name
    ,ADS_LAST_UPDATED_DATETIME_UTC as last_updated_ts
  from
    parsyl.prod_bronze.lineage_inbound_order_details
  
  union all
  
  select
    CUSTOMER_ID as customer_id
    ,CUSTOMER_NAME as customer_name
    ,ADS_LAST_UPDATED_DATETIME_UTC as last_updated_ts
  from
    parsyl.prod_bronze.lineage_outbound_order_details

  union all
  
  select
    CUSTOMER_ID as customer_id
    ,CUSTOMER_NAME as customer_name
    ,PALLET_TRANSACTION_DATETIME as last_updated_ts
  from
    parsyl.prod_bronze.lineage_pallet_transactions
)

,latest_changes as (
  select
    *
  from
    source
  where
    last_updated_ts > (
      select
        coalesce(max(last_updated_ts), 0::timestamp)
      from
        ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_customer
    )
  qualify
    row_number() over (
      partition by customer_id
      order by
        -- Sort unmasked before masked, then sort by last updated time.
        (case when lower(customer_name) = 'masked' then -1 else 1 end) desc
        ,last_updated_ts desc
    ) = 1
)

,renamed as (
  select
    *
  from
    latest_changes
)

,calculated as (
  select
    *
    ,case
      when lower(customer_name) = 'masked' then 'Masked'
      else 'Unmasked'
    end as customer_is_masked_indicator
    ,case
      when lower(customer_name) = 'masked' then '9999-12-31'::date
      else last_updated_ts::date
    end as customer_unmasked_date
  from
    renamed
)

,content_hash as (
  select
    *,
    xxhash64(customer_name) as content_hash
  from
    calculated
)

,hash_keys as (
  select
    *
    ,xxhash64(customer_id) as lineage_customer_pk
  from
    content_hash
)

,audit_meta as (
  select
    *
    ,${parsyl.audit_meta.audit_id} as audit_id
    ,'${parsyl.audit_meta.load_ts}'::timestamp as load_ts
  from
    hash_keys
)

,new_rows as (
  select
    updates.* except(customer_unmasked_date)
    ,customer_unmasked_date
  from
    audit_meta as updates
  where
    not exists (
      select 1
      from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_customer as existing
      where updates.customer_id = existing.customer_id
    )
)

,updated_rows as (
  select
    updates.* except(customer_unmasked_date)
    ,least(updates.customer_unmasked_date, existing.customer_unmasked_date) as customer_unmasked_date
  from
    audit_meta as updates
    inner join ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_customer as existing on
      updates.customer_id = existing.customer_id
      and updates.content_hash <> existing.content_hash
)

merge
  into ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_customer as dst
  using (
    select
      *,
      null as merge_key
    from
      new_rows
    union all
    select
      *,
      customer_id as merge_key
    from
      updated_rows
  ) as src
  on dst.customer_id = src.merge_key
  
  when matched then update set *
  when not matched then insert *


-- COMMAND ----------

-- MAGIC %md # Update `lineage_customer_enterprise`
-- MAGIC 
-- MAGIC Updates the `lineage_customer_enterprise` table as SCD Type 1

-- COMMAND ----------

with source as (
  select
    ULTIMATE_PARENT_CUSTOMER_ENTERPRISE_ID as enterprise_id
    ,ULTIMATE_PARENT_CUSTOMER_NAME as enterprise_name
    ,ADS_LAST_UPDATED_DATETIME_UTC as last_updated_ts
  from
    parsyl.prod_bronze.lineage_item
  
  union all
  
  select
    ULTIMATE_PARENT_CUSTOMER_ENTERPRISE_ID as enterprise_id
    ,ULTIMATE_PARENT_CUSTOMER_NAME as enterprise_name
    ,ADS_LAST_UPDATED_DATETIME_UTC as last_updated_ts
  from
    parsyl.prod_bronze.lineage_inbound_order_details
  
  union all
  
  select
    ULTIMATE_PARENT_CUSTOMER_ENTERPRISE_ID as enterprise_id
    ,ULTIMATE_PARENT_CUSTOMER_NAME as enterprise_name
    ,ADS_LAST_UPDATED_DATETIME_UTC as last_updated_ts
  from
    parsyl.prod_bronze.lineage_outbound_order_details

  union all
  
  select
    ULTIMATE_PARENT_CUSTOMER_ENTERPRISE_ID as enterprise_id
    ,ULTIMATE_PARENT_CUSTOMER_NAME as enterprise_name
    ,PALLET_TRANSACTION_DATETIME as last_updated_ts
  from
    parsyl.prod_bronze.lineage_pallet_transactions
)

,latest_changes as (
  select
    *
  from
    source
  where
    last_updated_ts > (
      select
        coalesce(max(last_updated_ts), 0::timestamp)
      from
        ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_enterprise
    )
  qualify
    row_number() over (
      partition by enterprise_id
      order by
        -- Sort unmasked before masked, then sort by last updated time.
        (case when lower(enterprise_name) = 'masked' then -1 else 1 end) desc
        ,last_updated_ts desc
    ) = 1
)

,renamed as (
  select
    * except(enterprise_id),
    enterprise_id::bigint as enterprise_id
  from
    latest_changes
)

,calculated as (
  select
    *
    ,case
      when lower(enterprise_name) = 'masked' then 'Masked'
      else 'Unmasked'
    end as enterprise_is_masked_indicator
    ,case
      when lower(enterprise_name) = 'masked' then '9999-12-31'::date
      else last_updated_ts::date
    end as enterprise_unmasked_date
  from
    renamed
)

,content_hash as (
  select
    *,
    xxhash64(enterprise_name) as content_hash
  from
    calculated
)

,hash_keys as (
  select
    *
    ,xxhash64(enterprise_id) as lineage_enterprise_pk
  from
    content_hash
)

,audit_meta as (
  select
    *
    ,${parsyl.audit_meta.audit_id} as audit_id
    ,'${parsyl.audit_meta.load_ts}'::timestamp as load_ts
  from
    hash_keys
)

,new_rows as (
  select
    updates.* except(enterprise_unmasked_date)
    ,enterprise_unmasked_date
  from
    audit_meta as updates
  where
    not exists (
      select 1
      from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_enterprise as existing
      where updates.enterprise_id = existing.enterprise_id
    )
)

,updated_rows as (
  select
    updates.* except(enterprise_unmasked_date)
    ,least(updates.enterprise_unmasked_date, existing.enterprise_unmasked_date) as enterprise_unmasked_date
  from
    audit_meta as updates
    inner join ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_enterprise as existing on
      updates.enterprise_id = existing.enterprise_id
      and updates.content_hash <> existing.content_hash
)

merge
  into ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_enterprise as dst
  using (
    select
      *,
      null as merge_key
    from
      new_rows
    union all
    select
      *,
      enterprise_id as merge_key
    from
      updated_rows
  ) as src
  on dst.enterprise_id = src.merge_key
  
  when matched then update set *
  when not matched then insert *


-- COMMAND ----------

-- MAGIC %md ## Update `lineage_lot`
-- MAGIC 
-- MAGIC Update the lineage_lot table as SCD Type 1

-- COMMAND ----------

with source as (
  select
    LOT_ID
    ,LOT_CODE
    ,LOT_REFERENCE
    ,ADS_LAST_UPDATED_DATETIME_UTC as last_updated_ts
  from
    parsyl.prod_bronze.lineage_inbound_order_details
  
  union all
  
  select
    LOT_ID
    ,null::string as LOT_CODE
    ,null::string as LOT_REFERENCE
    ,PALLET_TRANSACTION_DATETIME as last_updated_ts
  from
    parsyl.prod_bronze.lineage_pallet_transactions
)

,latest_changes as (
  select
    *
  from
    source
  where
    coalesce(trim(LOT_ID), '') <> ''
    and last_updated_ts > (
      select
        coalesce(max(last_updated_ts), 0::timestamp)
      from
        ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_lot
    )
  qualify
    row_number() over (
      partition by LOT_ID
      order by
        (case when coalesce(LOT_CODE, '') = '' then -1 else 1 end) desc
        ,(case when coalesce(LOT_REFERENCE, '') = '' then -1 else 1 end) desc
        ,last_updated_ts desc
    ) = 1
)

,renamed as (
  select
    LOT_ID as lot_id
    ,LOT_CODE as lot_code
    ,LOT_REFERENCE as lot_reference
    ,last_updated_ts
  from
    latest_changes
)

,calculated as (
  select
    *
  from
    renamed
)

,content_hash as (
  select
    *,
    xxhash64(lot_code, lot_reference) as content_hash
  from
    calculated
)

,hash_keys as (
  select
    *
    ,xxhash64(lot_id) as lineage_lot_pk
  from
    content_hash
)


,empty_key as (
  select
    lineage_lot_pk
    ,content_hash
    ,lot_id
    ,lot_code
    ,lot_reference
    ,last_updated_ts
  from hash_keys
  
  union all
  
  select
    0 as lineage_lot_pk
    ,0 as content_hash
    ,'' as lot_id
    ,'Unknown' as lot_code
    ,'Unknown' as lot_reference
    ,0::timestamp as last_updated_ts
)

,audit_meta as (
  select
    *
    ,${parsyl.audit_meta.audit_id} as audit_id
    ,'${parsyl.audit_meta.load_ts}'::timestamp as load_ts
  from
    empty_key
)

,new_rows as (
  select
    *
  from
    audit_meta as updates
  where
    not exists (
      select 1
      from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_lot as existing
      where updates.lot_id = existing.lot_id
    )
)

,updated_rows as (
  select
    *
  from
    audit_meta as updates
  where exists (
    select 1
    from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_lot as existing
    where
      updates.lot_id = existing.lot_id
      and updates.content_hash <> existing.content_hash
  )
)

merge
  into ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_lot as dst
  using (
    select
      *,
      null as merge_key
    from
      new_rows
    union all
    select
      *,
      lot_id as merge_key
    from
      updated_rows
  ) as src
  on dst.lot_id = src.merge_key
  
  when matched then update set *
  when not matched then insert *


-- COMMAND ----------

-- MAGIC %md ## Update `lineage_location`
-- MAGIC 
-- MAGIC Update the lineage_location table as SCD Type 1. Since there is no business key associated with the location information, each row is content-addressed, so an update to any property is refelcted as the insertion of a new row.

-- COMMAND ----------

with source as (
  select
    ORIGIN_LOCATION_CODE as location_code
    ,ORIGIN_LOCATION_NAME as location_name
    ,ORIGIN_ADDRESS_LINE1 as location_address_line1
    ,ORIGIN_ADDRESS_LINE2 as location_address_line2
    ,ORIGIN_ADDRESS_LINE3 as location_address_line3
    ,ORIGIN_CITY as location_city
    ,ORIGIN_STATE as location_state
    ,ORIGIN_COUNTRY as location_country
    ,ORIGIN_ZIP as location_zip
    ,ORIGIN_EMAIL as location_email
    ,ORIGIN_PHONE as location_phone
    ,ORIGIN_FAX as location_fax
    ,ADS_LAST_UPDATED_DATETIME_UTC as last_updated_ts
  from
    parsyl.prod_bronze.lineage_inbound_order_details
  
  union all
  
  select
    DESTINATION_LOCATION_CODE as location_code
    ,DESTINATION_LOCATION_NAME as location_name
    ,DESTINATION_ADDRESS_LINE1 as location_address_line1
    ,DESTINATION_ADDRESS_LINE2 as location_address_line2
    ,DESTINATION_ADDRESS_LINE3 as location_address_line3
    ,DESTINATION_CITY as location_city
    ,DESTINATION_STATE as location_state
    ,DESTINATION_COUNTRY as location_country
    ,DESTINATION_ZIP as location_zip
    ,DESTINATION_EMAIL as location_email
    ,DESTINATION_PHONE as location_phone
    ,DESTINATION_FAX as location_fax
    ,ADS_LAST_UPDATED_DATETIME_UTC as last_updated_ts
  from
    parsyl.prod_bronze.lineage_outbound_order_details
)

,content_hash as (
  select
    *,
    xxhash64(location_code, location_name, location_address_line1, location_address_line2, location_address_line3, location_city, location_state, location_country, location_zip, location_email, location_phone, location_fax) as content_hash
  from
    source
)

,latest_changes as (
  select
    *
  from
    content_hash
  where
    last_updated_ts > (
      select
        coalesce(max(last_updated_ts), 0::timestamp)
      from
        ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_location
    )
  qualify
    row_number() over (
      partition by content_hash
      order by last_updated_ts desc
    ) = 1
)

,renamed as (
  select
    coalesce(location_code, 'Unknown') as location_code
    ,coalesce(location_name, 'Unknown') as location_name
    ,coalesce(location_address_line1, 'Unknown') as location_address_line1
    ,coalesce(location_address_line2, 'Unknown') as location_address_line2
    ,coalesce(location_address_line3, 'Unknown') as location_address_line3
    ,coalesce(location_city, 'Unknown') as location_city
    ,coalesce(location_state, 'Unknown') as location_state
    ,coalesce(location_country, 'Unknown') as location_country
    ,coalesce(location_zip, 'Unknown') as location_zip
    ,coalesce(location_email, 'Unknown') as location_email
    ,coalesce(location_phone, 'Unknown') as location_phone
    ,coalesce(location_fax, 'Unknown') as location_fax
    ,content_hash
    ,last_updated_ts
  from
    latest_changes
)

,calculated as (
  select
    *
    ,case
      when lower(location_name) = 'masked' then 'Masked'
      else 'Unmasked'
    end as location_is_masked_indicator
    ,case
      when lower(location_name) = 'masked' then '9999-12-31'::date
      else last_updated_ts::date
    end as location_unmasked_date
    ,case
      when
        lower(location_name) like '%dump%'
        or lower(location_code) like '%dump%'
        or lower(location_name) like '%destroy%'
        or lower(location_code) like '%destroy%'
      then 'Dump'  
      else 'Not Dump'
    end as location_is_dump_indicator
    ,case
      when
        lower(location_name) like '%return%'
        or lower(location_code) like '%return%'
        or lower(location_address_line1) like '%return%'
      then 'Return'  
      else 'Not Return'
    end as location_is_return_indicator
  from
    renamed
)

,hash_keys as (
  select
    *
    ,xxhash64('NO BUSINESS ID', content_hash) as lineage_location_pk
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

,new_rows as (
  select
    *
  from
    audit_meta as updates
  where
    not exists (
      select 1
      from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_location as existing
      where updates.lineage_location_pk = existing.lineage_location_pk
    )
)

insert into ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_location (
  lineage_location_pk
  ,location_name
  ,location_code
  ,location_address_line1
  ,location_address_line2
  ,location_address_line3
  ,location_city
  ,location_state
  ,location_country
  ,location_zip
  ,location_email
  ,location_phone
  ,location_fax
  ,location_is_dump_indicator
  ,location_is_return_indicator
  ,location_is_masked_indicator
  ,location_unmasked_date
  ,audit_id
  ,load_ts
  ,last_updated_ts
  ,content_hash
)
select
  lineage_location_pk
  ,location_name
  ,location_code
  ,location_address_line1
  ,location_address_line2
  ,location_address_line3
  ,location_city
  ,location_state
  ,location_country
  ,location_zip
  ,location_email
  ,location_phone
  ,location_fax
  ,location_is_dump_indicator
  ,location_is_return_indicator
  ,location_is_masked_indicator
  ,location_unmasked_date
  ,audit_id
  ,load_ts
  ,last_updated_ts
  ,content_hash
from new_rows
