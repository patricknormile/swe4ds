-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Build Location Index
-- MAGIC 
-- MAGIC This notebook create the H3 index that is used to join entities with lat/lon data to an entry in the `hub_locale` table in the business vault. The full details of this process are [documented in Notion](https://www.notion.so/parsylhq/Geospatial-Data-fdd7df5b390d4c3bac18e20b604ea56f).

-- COMMAND ----------

-- MAGIC %scala
-- MAGIC dbutils.widgets.dropdown("Target Catalog", "parsyl_dev", List("parsyl","parsyl_dev"))
-- MAGIC val target_catalog = dbutils.widgets.get("Target Catalog")
-- MAGIC 
-- MAGIC spark.conf.set("parsyl.target_catalog", target_catalog)

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## Set up index table
-- MAGIC 
-- MAGIC Create the table for the location index. This table will be populated from the location-related geometry satellites in the raw vault and linked to a locale in the business vault.

-- COMMAND ----------

--create table if not exists ${parsyl.target_catalog}.etl_geolocation.idx_h3_r8 (
create or replace table ${parsyl.target_catalog}.etl_geolocation.idx_h3_r8 (
  h3_cell_id bigint
  ,locality_hk string
  ,load_dts timestamp comment 'Load timestamp of the row from which the index was generated'
  ,level tinyint
  ,primary key (h3_cell_id)
  -- We cannot use a foreign key constraint, because Databricks enforces that the target
  -- column is a primary key on its table, and dbt/dbtvault does not support constraints
  -- set on table creation.
  -- ,foreign key (locality_hk) references ${parsyl.target_catalog}.business_vault.hub_locality (locality_hk)
);

-- COMMAND ----------

-- MAGIC %scala
-- MAGIC val result = spark.sql("""
-- MAGIC   select
-- MAGIC     coalesce(max(load_dts)::bigint, -1)
-- MAGIC   from 
-- MAGIC     ${parsyl.target_catalog}.etl_geolocation.idx_h3_r8
-- MAGIC """)
-- MAGIC 
-- MAGIC spark.conf.set("parsyl.max_load_dts", result.head().getLong(0))

-- COMMAND ----------

-- MAGIC %md
-- MAGIC ## Load geometry from vault
-- MAGIC 
-- MAGIC Load the geometry data from the data vault, starting with country and working down to the more granular levels so that a more granular geometry overwrites the cells of a higher geometry.

-- COMMAND ----------

insert into ${parsyl.target_catalog}.etl_geolocation.idx_h3_r8 (h3_cell_id, locality_hk, level, load_dts)
select
  explode(h3_polyfillash3(s_c.geometry, 8)) as h3_cell_id
  ,l_cl.locality_hk
  ,1 as level
  ,s_c.load_dts
from
  ${parsyl.target_catalog}.business_vault.lnk_country_locality as l_cl
  inner join ${parsyl.target_catalog}.raw_vault.sat_country as s_c using(country_hk)
where s_c.load_dts > ${parsyl.max_load_dts}::timestamp

-- COMMAND ----------

merge
  into ${parsyl.target_catalog}.etl_geolocation.idx_h3_r8 as dst
  using (
    select
      explode(h3_polyfillash3(s_r.geometry, 8)) as h3_cell_id
      ,l_lr.locality_hk
      ,2 as level
      ,s_r.load_dts
    from
      ${parsyl.target_catalog}.business_vault.lnk_locality_region as l_lr
      inner join ${parsyl.target_catalog}.raw_vault.sat_region as s_r using(region_hk)
      where s_r.load_dts > ${parsyl.max_load_dts}::timestamp
    qualify
      row_number() over (partition by h3_cell_id order by locality_hk asc) = 1
  ) as src
  on dst.h3_cell_id = src.h3_cell_id
  
  when matched then update set
    locality_hk = src.locality_hk
    ,level = src.level
    ,load_dts = src.load_dts
  
  when not matched then insert *

-- COMMAND ----------

merge
  into ${parsyl.target_catalog}.etl_geolocation.idx_h3_r8 as dst
  using (
    select
      explode(h3_polyfillash3(s_s.geometry, 8)) as h3_cell_id
      ,l_ls.locality_hk
      ,3 as level
      ,s_s.load_dts
    from
      ${parsyl.target_catalog}.business_vault.lnk_locality_subdivision as l_ls
      inner join ${parsyl.target_catalog}.raw_vault.sat_subdivision as s_s using(subdivision_hk)
      where s_s.load_dts > ${parsyl.max_load_dts}::timestamp
    qualify
      row_number() over (partition by h3_cell_id order by locality_hk asc) = 1
  ) as src
  on dst.h3_cell_id = src.h3_cell_id
  
  when matched then update set
    locality_hk = src.locality_hk
    ,level = src.level
    ,load_dts = src.load_dts
  
  when not matched then insert *

-- COMMAND ----------

merge
  into ${parsyl.target_catalog}.etl_geolocation.idx_h3_r8 as dst
  using (
    select
      explode(h3_polyfillash3(s_c.geometry, 8)) as h3_cell_id
      ,l_cl.locality_hk
      ,4 as level
      ,s_c.load_dts
    from
      ${parsyl.target_catalog}.business_vault.lnk_city_locality as l_cl
      inner join ${parsyl.target_catalog}.raw_vault.sat_city as s_c using(city_hk)
      where s_c.load_dts > ${parsyl.max_load_dts}::timestamp
    qualify
      row_number() over (partition by h3_cell_id order by locality_hk asc) = 1
  ) as src
  on dst.h3_cell_id = src.h3_cell_id
  
  when matched then update set
    locality_hk = src.locality_hk
    ,level = src.level
    ,load_dts = src.load_dts
  
  when not matched then insert *

-- COMMAND ----------

merge
  into ${parsyl.target_catalog}.etl_geolocation.idx_h3_r8 as dst
  using (
    select
      explode(h3_polyfillash3(s_n.geometry, 8)) as h3_cell_id
      ,l_ln.locality_hk
      ,4 as level
      ,s_n.load_dts
    from
      ${parsyl.target_catalog}.business_vault.lnk_locality_neighborhood as l_ln
      inner join ${parsyl.target_catalog}.raw_vault.sat_neighborhood as s_n using(neighborhood_hk)
      where s_n.load_dts > ${parsyl.max_load_dts}::timestamp
    qualify
      row_number() over (partition by h3_cell_id order by locality_hk asc) = 1
  ) as src
  on dst.h3_cell_id = src.h3_cell_id
  
  when matched then update set
    locality_hk = src.locality_hk
    ,level = src.level
    ,load_dts = src.load_dts
  
  when not matched then insert *
