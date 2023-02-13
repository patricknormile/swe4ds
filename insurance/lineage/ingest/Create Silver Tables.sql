-- Databricks notebook source
-- MAGIC %python
-- MAGIC dbutils.widgets.dropdown('Target Catalog','parsyl_dev',['parsyl','parsyl_dev'])
-- MAGIC target_catalog = dbutils.widgets.get('Target Catalog')
-- MAGIC target_schema = "prod_silver"
-- MAGIC 
-- MAGIC spark.conf.set('parsyl.target_catalog', target_catalog)
-- MAGIC spark.conf.set('parsyl.target_schema', target_schema)

-- COMMAND ----------

-- MAGIC %md ## Create dimension tables
-- MAGIC 
-- MAGIC Create dimension tables for dimensions shared from Lineage. Some of these tables correspond to tables ingested in the `Ingest Shared Tables` notbook, while others are created from dimension values denormalized onto the fact tables shared by Lineage.

-- COMMAND ----------

create or replace table ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_item (
    -- primary key
    lineage_item_pk bigint not null
    
    -- business key
    ,item_id string not null
    
    -- foreign keys
    ,lineage_commodities_key bigint not null
    
    -- validity timestamps
    ,valid_from timestamp not null
    ,valid_until timestamp not null

    -- timestamps
    ,ads_last_updated_datetime_utc timestamp
    
    -- intrinsic attributes
    ,freight_type string
    ,room_type string
    ,description string
    ,product_code string
    ,universal_product_code string
    ,is_odor_sensitive_indicator string
    ,is_stackable_indicator string
    ,shelf_life_days int
    ,shelf_life_on_delivery_days int
    ,temperature_category string
    ,temperature_quantile_15_9 float
    ,temperature_quantile_50 float
    ,temperature_quantile_84_1 float

    -- denormalized_attributes
    ,ultimate_parent_customer_name string
    ,customer_name string
    ,item_category_description string
    ,item_category string

    -- calculated attributes
    ,net_weight_lbs float
    ,package_tare_weight_lbs float
    ,case_width_inches float
    ,case_length_inches float
    ,case_height_inches float
    ,min_acceptable_temperature_celsius float
    ,max_acceptable_temperature_celsius float
    
    -- metadata
   ,audit_id bigint not null
   ,load_ts timestamp not null
   ,content_hash bigint not null
    
    -- constraints
    ,constraint lineage_item_pk PRIMARY KEY (lineage_item_pk)
)
comment 'SCD Type 2 table for tracking Lineage item attributes'

-- COMMAND ----------

create or replace table ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_customer (
  -- primary key
  lineage_customer_pk bigint not null
  
  -- business key
  ,customer_id string not null
  
  -- dimension attributes
  ,customer_name string
  ,customer_is_masked_indicator string
  ,customer_unmasked_date date
  
  -- metadata
  ,audit_id bigint not null
  ,load_ts timestamp not null
  ,last_updated_ts timestamp not null
  ,content_hash bigint not null
  
  -- constraints
  ,constraint lineage_customer_pk PRIMARY KEY (lineage_customer_pk)
)
comment 'SCD Type 1 table for tracking Lineage customer names and masking status'

-- COMMAND ----------

create or replace table ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_lot (
    -- primary key
    lineage_lot_pk bigint not null
    
    -- business key
    ,lot_id string not null
    
    -- intrinsic attributes
    ,lot_code string
    ,lot_reference string
    
    -- metadata
   ,audit_id bigint not null
   ,load_ts timestamp not null
   ,last_updated_ts timestamp not null
   ,content_hash bigint not null
    
    -- constraints
    ,constraint lineage_lot_pk PRIMARY KEY (lineage_lot_pk)
)
comment 'SCD Type 1 table for tracking Lineage lots'

-- COMMAND ----------

create or replace table ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_location (
  -- primary key
  lineage_location_pk bigint not null
  
  -- NOTE: it would be helpful for Lineage to include a location_id on the inbound/outbound tables

  -- attributes
  ,location_name string
  ,location_code string
  ,location_address_line1 string
  ,location_address_line2 string
  ,location_address_line3 string
  ,location_city string
  ,location_state string
  ,location_country string
  ,location_zip string
  ,location_email string
  ,location_phone string
  ,location_fax string
  ,location_is_dump_indicator string
  ,location_is_return_indicator string
  ,location_is_masked_indicator string
  ,location_unmasked_date date
  
  -- metadata
  ,audit_id bigint
  ,load_ts timestamp not null
  ,last_updated_ts timestamp not null
  ,content_hash bigint
  
  -- constraints
  ,constraint lineage_location_pk PRIMARY KEY (lineage_location_pk)
)
comment 'SCD Type 1 table for tracking Lineage locations'

-- COMMAND ----------

create or replace view ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_origin
  comment "Lineage locations viewed as a shipment origin"
  as select
    lineage_location_pk as lineage_origin_pk
    ,location_name as origin_name
    ,location_code as origin_code
    ,location_address_line1 as origin_address_line1
    ,location_address_line2 as origin_address_line2
    ,location_address_line3 as origin_address_line3
    ,location_city as origin_city
    ,location_state as origin_state
    ,location_country as origin_country
    ,location_zip as origin_zip
    ,location_email as origin_email
    ,location_phone as origin_phone
    ,location_fax as origin_fax
    ,location_is_masked_indicator as origin_is_masked_indicator
    ,location_unmasked_date as origin_unmasked_date
  from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_location

-- COMMAND ----------

create or replace view ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_destination
  comment "Lineage locations viewed as a shipment destination"
  as select
    lineage_location_pk as lineage_destination_pk
    ,location_name as destination_name
    ,location_code as destination_code
    ,location_address_line1 as destination_address_line1
    ,location_address_line2 as destination_address_line2
    ,location_address_line3 as destination_address_line3
    ,location_city as destination_city
    ,location_state as destination_state
    ,location_country as destination_country
    ,location_zip as destination_zip
    ,location_email as destination_email
    ,location_phone as destination_phone
    ,location_fax as destination_fax
    ,location_is_return_indicator as destination_is_return_indicator
    ,location_is_dump_indicator as destination_is_dump_indicator
    ,location_is_masked_indicator as destination_is_masked_indicator
    ,location_unmasked_date as destination_unmasked_date
  from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_location

-- COMMAND ----------

create or replace table ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_enterprise (
  -- primary key
  lineage_enterprise_pk bigint not null
  
  -- business key
  ,enterprise_id bigint not null
  
  -- attributes
  ,enterprise_name string
  ,enterprise_is_masked_indicator string
  ,enterprise_unmasked_date date
  
  -- metadata
  ,audit_id bigint not null
  ,load_ts timestamp not null
  ,last_updated_ts timestamp not null
  ,content_hash bigint not null
  
  -- constraints
  ,constraint lineage_enterprise_pk PRIMARY KEY (lineage_enterprise_pk)
);

-- COMMAND ----------

create or replace view ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_ultimate_parent_enterprise
  comment "Lineage enterprises viewed as an ultimate parent enterprise"
  as select
    lineage_enterprise_pk as lineage_ultimate_parent_enterprise_pk
    ,enterprise_id as ultimate_parent_enterprise_id
    ,enterprise_name as ultimate_parent_enterprise_name
    ,enterprise_is_masked_indicator as ultimate_parent_enterprise_is_masked_indicator
    ,enterprise_unmasked_date as ultimate_parent_enterprise_unmasked_date
  from ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_enterprise

-- COMMAND ----------

-- MAGIC %md ## Create fact tables
-- MAGIC 
-- MAGIC Create a silver table for each fact table shared by Lineage.
-- MAGIC 
-- MAGIC As part of this process, we make several changes from the source tables:
-- MAGIC 
-- MAGIC 1. Omit the properties that we are not interested in
-- MAGIC 2. Move dimension attributes to separate dimension tables (created previously). Where we do not have a dimension key present on the table, we create a surrogate key as a hash of the dimension values.
-- MAGIC 3. Rename the foreign keys after the tables that they reference (e.g. `facility_id` -> `lineage_facility_id`)
-- MAGIC 4. Partition the table based on the natural timestamp of the fact.
-- MAGIC 5. Add informational primary and foreign key constraints. These serve as important metadata, but they are not enforced.

-- COMMAND ----------

create or replace table ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_inbound_order_details (
  -- primary key
  lineage_inbound_order_details_pk bigint not null
  
  -- business key
  ,inbound_order_detail_id string not null

  -- foreign keys
  ,lineage_facility_id bigint not null
  ,lineage_customer_pk bigint not null
  ,lineage_item_pk bigint not null
  ,lineage_commodities_key bigint not null
  ,lineage_lot_pk bigint not null
  ,lineage_ultimate_parent_enterprise_pk bigint not null
  ,lineage_origin_pk bigint not null
  
  -- timestamps
  ,received_datetime timestamp not null
  ,ads_last_updated_datetime_utc timestamp not null
  
  -- partition columns
  ,year int generated always as (year(received_datetime))
  ,month int generated always as (month(received_datetime))
  
  -- degenerate dimensions
  ,lineage_ods_inbound_order_id string
  ,purchase_order_number string
  ,is_returned_order_indicator string

  -- measures
  ,average_temperature float
  
  -- metadata
  ,audit_id bigint not null
  ,load_ts timestamp not null
  ,last_updated_ts timestamp not null
  
  -- constraints
  ,constraint lineage_inbound_order_details_pk PRIMARY KEY (lineage_inbound_order_details_pk)
)
partitioned by (year, month)

-- COMMAND ----------

create or replace table ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_outbound_order_details (
  -- primary key
  lineage_outbound_order_details_pk bigint not null
  
  -- business key
  ,outbound_order_detail_id string not null

  -- foreign keys
  ,lineage_facility_id bigint not null
  ,lineage_customer_pk bigint not null
  ,lineage_item_pk bigint not null
  ,lineage_commodities_key bigint not null
  ,lineage_ultimate_parent_enterprise_pk bigint not null
  ,lineage_destination_pk bigint not null
  
    -- timestamps
  ,shipped_datetime timestamp not null
  ,ads_last_updated_datetime_utc timestamp not null
  
  -- partition columns
  ,year int generated always as (year(shipped_datetime))
  ,month int generated always as (month(shipped_datetime))
  
  -- degenerate dimensions
  ,lineage_ods_outbound_order_id string
  ,sales_order_number string
  ,is_dumped_order_indicator string
  ,is_returned_order_indicator string
  
  -- metadata
  ,audit_id bigint not null
  ,load_ts timestamp not null
  ,last_updated_ts timestamp not null
  
  -- constraints
  ,constraint lineage_outbound_order_details_pk PRIMARY KEY (lineage_outbound_order_details_pk)
)
partitioned by (year, month)

-- COMMAND ----------

create or replace table ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_pallet_transactions (
  -- primary key
  lineage_pallet_transactions_pk bigint not null
  
  -- business key
  ,pallet_transaction_id string not null

  -- foreign keys
  ,lineage_facility_id bigint not null
  ,lineage_customer_pk bigint not null
  ,lineage_lot_pk bigint not null
  ,lineage_ultimate_parent_enterprise_pk bigint not null
  
    -- timestamps
  ,pallet_transaction_datetime timestamp
  
    -- partition columns
  ,year int generated always as (year(pallet_transaction_datetime))
  ,month int generated always as (month(pallet_transaction_datetime))
  
  -- degenerate dimensions
  ,lineage_ods_outbound_order_id string
  ,outbound_order_line_number string
  ,transaction_status_description string

  -- measures
  ,net_pallet_change smallint -- convert from decimal
  ,net_case_quantity_change smallint -- convert from decimal
  
  -- metadata
  ,audit_id bigint not null
  ,load_ts timestamp not null
  
  -- constraints
  ,constraint lineage_pallet_transactions_pk PRIMARY KEY (lineage_pallet_transactions_pk)
)
partitioned by (year, month)

-- COMMAND ----------

create or replace table ${parsyl.target_catalog}.${parsyl.target_schema}.lineage_inventory (
  -- primary key
  id bigint

  -- foreign keys
  ,facility_id bigint
  ,customer_id string
  ,item_id string
  ,outbound_order_detail_id string
  ,inbound_order_detail_id string
  ,ultimate_parent_customer_enterprise_id bigint

  -- timestamps
  ,received_datetime timestamp
  ,shipped_datetime timestamp
  
  -- partition columns
  ,year int generated always as (year(received_datetime))
  ,month int generated always as (month(received_datetime))

  -- denormalized attributes
  ,origin_location_code string
  ,origin_location_name string
  ,origin_address_line1 string
  ,origin_city string
  ,origin_state string
  ,origin_zip string
  ,destination_location_code string
  ,destination_location_name string
  ,destination_address_line1 string
  ,destination_city string
  ,destination_state string
  ,destination_zip string
  ,product_description string
  ,inbound_purchase_order_number string
  ,warehouse_customer_name string
  ,temp_category string
  ,item_category_description string
  ,product_code string
  ,returned string
  ,facility_name string
  ,excursion_flag boolean
  ,dumped string
  ,commodity string
  ,outbound_sales_order_number string
  ,customer_name string

  -- measures
  ,dwell_time int
  ,min_recommended_temp decimal(11,1)
  ,max_recommended_temp decimal(11,1)
  ,avg_temperature float
  ,quantity bigint

  -- metadata
  ,audit_id bigint not null
  ,load_ts timestamp not null

  -- constraints
  ,constraint lineage_inventory_pk PRIMARY KEY (id)
)
partitioned by (year, month)
