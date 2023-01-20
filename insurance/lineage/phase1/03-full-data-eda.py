# Databricks notebook source
# MAGIC %md # EDA of Full Lineage data share

# COMMAND ----------

# MAGIC %run "./lineage-config"

# COMMAND ----------

# MAGIC %md ## Items

# COMMAND ----------

products = sqlContext.sql("select * from parsyl.prod_bronze.lineage_item").cache()

# COMMAND ----------

products.describe().display()

# COMMAND ----------

for c in products.columns:
    temp = products.select(col(c))
    print(f"Column = {c}")
    print(f"Fraction filled = {temp.dropna().count()/temp.count()}")
    print("")

# COMMAND ----------

products.display()

# COMMAND ----------

products.groupby("TONNAGE_GROUP").agg(f.count(lit(1))).display()

# COMMAND ----------

products.groupby("ITEM_CATEGORY").agg(f.count(lit(1))).display()

# COMMAND ----------

products.groupby("ROOM_TYPE").agg(f.count(lit(1))).display()

# COMMAND ----------

products.groupby("ITEM_CATEGORY_DESCRIPTION").agg(f.count(lit(1))).display()

# COMMAND ----------

# MAGIC %md ### Item_code vs Item_id
# MAGIC Which should I use as the unique identifier?

# COMMAND ----------

codes = sqlContext.sql("select item_code, count(*) as cnt from parsyl.prod_bronze.lineage_item group by item_code")
codes.sort(col("cnt").desc()).display()

# COMMAND ----------

codes = sqlContext.sql("select item_id, count(*) as cnt from parsyl.prod_bronze.lineage_item group by item_id")
codes.sort(col("cnt").desc()).display()

# COMMAND ----------

codes = sqlContext.sql("select product_code, count(*) as cnt from parsyl.prod_bronze.lineage_item group by product_code")
codes.sort(col("cnt").desc()).display()

# COMMAND ----------

sqlContext.sql("select * from parsyl.prod_bronze.lineage_item where item_code='100000759_0004504_0004504_OF_100000759'").display()

# COMMAND ----------

sqlContext.sql("select * from parsyl.prod_bronze.lineage_item where item_code='85147072A_0017296_0017296_OF_0147072000'").display()

# COMMAND ----------

sqlContext.sql("select * from parsyl.prod_bronze.lineage_item where product_code='100000759'").display()

# COMMAND ----------

# MAGIC %md Item_id is unique whereas item_code seems to be for same item, different iterations of the same customer (different warehouse locations, different contract maybe?). There can be subtle differences in the category and measurements but they all typically round to the same, indicating that they are the same object. Item_id is used as the join key with the other columns so probably more precise to use that. However, for commodity categorization, item_code would be sufficient I think. <br><br>
# MAGIC Product code is even more general. It can be for different customers. Same general description, again with slightly different specs.

# COMMAND ----------

# MAGIC %md ### Freight Type
# MAGIC Some of these are obvious and some are not. Group together as best we can for now.

# COMMAND ----------

(products
     .groupby(f.lower("FREIGHT_TYPE"))
     .agg(f.count(lit(1)))
).display()

# COMMAND ----------

frozen = ["froz","frozen"]
fresh = ["fres","fre","fresh"]
dry = ["dry"]
icecream = ['icec',"icecream"]
cool = ["cool","cooler"]


# COMMAND ----------

# MAGIC %md #### Examining some unknown categories
# MAGIC - 85 = cigarettes, all from customer_code=AGDC
# MAGIC - 55 = a lot of pizza stuff, puff pastry, desserts. All General Mills. I think it's all frozen but I'm not sure without probe temps.
# MAGIC <br> <br>
# MAGIC It's possible that some big customers have their own freight category that doesn't have to do with fresh / frozen? Need feedback from a SME.

# COMMAND ----------

products.filter(col("FREIGHT_TYPE")=='85').display()

# COMMAND ----------

# MAGIC %md ## Inbound orders

# COMMAND ----------

inbound = sqlContext.sql("select * from parsyl.prod_bronze.lineage_inbound_order_details")

# COMMAND ----------

# MAGIC %md ### Unique id
# MAGIC ods_inbound_order_id or inbound_order_detail_id?

# COMMAND ----------

counts = sqlContext.sql("select ods_inbound_order_id,count(*) as cnt from parsyl.prod_bronze.lineage_inbound_order_details group by ods_inbound_order_id")
counts.sort(col("cnt").desc()).display()

# COMMAND ----------

counts = sqlContext.sql("select inbound_order_detail_id,count(*) as cnt from parsyl.prod_bronze.lineage_inbound_order_details group by inbound_order_detail_id")
counts.sort(col("cnt").desc()).display()

# COMMAND ----------

sqlContext.sql("select * from parsyl.prod_bronze.lineage_inbound_order_details where ods_inbound_order_id = 'I_7_2590285'").display()

# COMMAND ----------

# MAGIC %md Inbound_order_detail_id is unique for this table. ODS_inbound_order_id can have different items, different quantities.

# COMMAND ----------

# MAGIC %md ### Warehouses

# COMMAND ----------

inbound.groupby("facility_id").agg(f.count(lit(1))).display()

# COMMAND ----------

facilities = sqlContext.sql("select * from parsyl.prod_bronze.lineage_facility")

facilities_match = (facilities
                      .withColumnRenamed("id","facility_id")
                     .join(inbound,on='facility_id',how='left'))

# COMMAND ----------

#Facilities not in the shared dataset
(facilities_match
     .filter((col("inbound_order_detail_id").isNull()) & (~col("name").like("AU%")))
     .dropDuplicates(["name"])
).display()

# COMMAND ----------

#Facilities IN the shared dataset
(facilities_match
     .filter((col("inbound_order_detail_id").isNotNull()))
     .dropDuplicates(["name"])
).display()

# COMMAND ----------

# MAGIC %md Checking a few specific locations

# COMMAND ----------

#Nothing from Sharon MA
facilities_match.filter(col("city")=='Sharon').display()

# COMMAND ----------

#Nothing from Miami
facilities_match.filter(f.lower(col("name")).like("%miami%")).display()

# COMMAND ----------

facilities_match.filter(f.lower(col("city")).like("%los%angeles%")).display()

# COMMAND ----------

# MAGIC %md #### New warehouses?
# MAGIC Are there actually any new warehouse inventories over what they previously gave us?

# COMMAND ----------

overlap = sqlContext.sql("""
    select old.facility_id as old_id, new.facility_id as new_id
    from
        ((select distinct facility_id from parsyl.prod_bronze.lineage_inventory) as old
        full outer join
        (select distinct facility_id from parsyl.prod_bronze.lineage_inbound_order_details) as new
        on old.facility_id = new.facility_id)""")
overlap.display()

# COMMAND ----------

print(f"Number of same facilities = {overlap.filter(col('old_id').isNotNull() & col('new_id').isNotNull()).count()}")
print(f"Number of new facilities = {overlap.filter(col('old_id').isNull() & col('new_id').isNotNull()).count()}")
print(f"Number of removed facilities = {overlap.filter(col('old_id').isNotNull() & col('new_id').isNull()).count()}")

# COMMAND ----------

# MAGIC %md  Missing lat, long for 12 facilities that are included in our new dataset.

# COMMAND ----------

sqlContext.sql("""
select distinct f.* from parsyl.prod_silver.lineage_facility f
inner join
parsyl.prod_bronze.lineage_inbound_order_details i
    on f.id = i.facility_id
where f.latitude is null or f.longitude is null""").display()

# COMMAND ----------

# Export facility lat long for google maps overlay
coords = sqlContext.sql("""
select distinct f.latitude, f.longitude from parsyl.prod_silver.lineage_facility f
inner join
parsyl.prod_bronze.lineage_inbound_order_details i
    on f.id = i.facility_id
where f.latitude is not null and f.longitude is not null""")

# COMMAND ----------

# Fraction of warehouses that we have in the US
all_us = sqlContext.sql("""select count(*) from parsyl.prod_silver.lineage_facility f
    where state is not null and timezoneName like 'America%'""")
warehouses = sqlContext.sql("""select count(*) from
    (select distinct name from parsyl.prod_silver.lineage_facility f
    inner join
    parsyl.prod_bronze.lineage_inbound_order_details i
        on f.id = i.facility_id
    where state is not null and timezoneName like 'America%')""")
print(f"US facilities = {all_us.collect()[0][0]}, facilities with data = {warehouses.collect()[0][0]}, fraction of facilities with data = {warehouses.collect()[0][0]/all_us.collect()[0][0]}")

# COMMAND ----------

# MAGIC %md ## Outbound orders

# COMMAND ----------

outbound = sqlContext.sql("select * from parsyl.prod_bronze.lineage_outbound_order_details")

# COMMAND ----------

# MAGIC %md ### Dumped
# MAGIC Waiting for lineage to unmask the destination details to help with this field. Luckily sales_order_number was the most common field.

# COMMAND ----------

dumped = outbound.filter(f.lower(col("sales_order_number")).like("%dump%"))
dumped.display()

# COMMAND ----------


