# Databricks notebook source
# MAGIC %run "./lineage-config"

# COMMAND ----------

# MAGIC %md #Locations

# COMMAND ----------

# MAGIC %md ## Origin and destination
# MAGIC In inventory dataset. <br>
# MAGIC Did some exploring in SQL. There are definitely instances of goods moving between lineage facilities. Interestingly, some of them are real and some appear to be in error (e.g.,  a pallet is moving to and from the same lineage facility.)

# COMMAND ----------

inventory = sqlContext.sql("select * from parsyl.prod_bronze.lineage_inventory").cache()

# COMMAND ----------

inventory_lineage = inventory.filter((f.lower(col("origin_location_name")).like("%lineage%")) | (f.lower(col("destination_location_name")).like("%lineage%")))

# COMMAND ----------

inventory_lineage.display()

# COMMAND ----------

print(f"Fraction of lineage shipments coming from a lineage facility to somewhere else = {inventory_lineage.filter((f.lower(col('origin_location_name')).like('%lineage%')) & ~(f.lower(col('destination_location_name')).like('%lineage%'))).count()/inventory.count()}")
print(f"Fraction of lineage shipments coming from somewhere else to a lineage facility = {inventory_lineage.filter(~(f.lower(col('origin_location_name')).like('%lineage%')) & (f.lower(col('destination_location_name')).like('%lineage%'))).count()/inventory.count()}")
print(f"Fraction of lineage shipments coming to AND from a lineage facility = {inventory_lineage.filter((f.lower(col('origin_location_name')).like('%lineage%')) & (f.lower(col('destination_location_name')).like('%lineage%'))).count()/inventory.count()}")

# COMMAND ----------

# MAGIC %md ## Track betwen facilities
# MAGIC Can we identify the same shipment in different facilities? <br>
# MAGIC Yup! Can match between inbound purchase order and outbound sales order

# COMMAND ----------

#Look at some examples
inventory.filter(col("inbound_purchase_order_number")=='5000014767').display()

# COMMAND ----------

# MAGIC %md Interesting aside: Noticed a destination location name = 'lineage dumpster' with a outbound sales order = dumpdestroy3. Is this a loss?

# COMMAND ----------

# MAGIC %md #Losses
# MAGIC Look at goods sent to dumpsters. We could use to determine loss rate. Do temperatures give a cause? Who is at fault?

# COMMAND ----------

dumped = inventory.filter(f.lower(col("destination_location_name")).like('%dump%'))
dumped.display()

# COMMAND ----------

# MAGIC %md Looks like a lot of them are scheduled dumps. Maybe of old products that have expired? <br>
# MAGIC Some specify that it was by request of customer. <br>
# MAGIC Could also be recalls

# COMMAND ----------

print(f"Fraction of lineage shipments that are dumped = {dumped.count()/inventory.count()}")

# COMMAND ----------

(dumped
     .groupBy("destination_location_name","destination_address_line1")
     .agg(f.count(lit(1)).alias("number"))
     .sort(col("number").desc())).display()

# COMMAND ----------

(dumped
     .groupBy("warehouse_customer_name")
     .agg(f.count(lit(1)).alias("number"))
     .sort(col("number").desc())).display()

# COMMAND ----------

print(f"Fraction with a temperature reading = {dumped.dropna(subset='average_temperature').count()/dumped.count()}")

# COMMAND ----------

dumped.toPandas().average_temperature.hist()

# COMMAND ----------

# MAGIC %md Based on temperatures, some of these definitely look like dumps due to excursions. <br>
# MAGIC Some also have outbound sales order = 'Return.' Does this imply the shipment was rejected at the original outbout and returned? Perhaps it was out of temperature on the original outbound shipment. <br> <br>
# MAGIC See example below of chicken tenders with an average temp of 72 deg. Definitely dumped because of temp. But who is at fault?

# COMMAND ----------

(dumped
    .filter(col("average_temperature")>41)).display()

# COMMAND ----------


