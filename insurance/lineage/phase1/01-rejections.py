# Databricks notebook source
# MAGIC %run "./lineage-config"

# COMMAND ----------

# MAGIC %md # Dumped

# COMMAND ----------

inventory = sqlContext.sql("select * from prod_silver.lineage_inventory").cache()

# COMMAND ----------

inventory.display()

# COMMAND ----------

dumped = inventory.filter(f.lower(col("destination_location_name")).like('%dump%') | 
                          f.lower(col("destination_location_code")).like("%dump%") | 
                          f.lower(col("outbound_sales_order_number")).like("%dump%") |
                          f.lower(col("destination_address_line1")).like("%dump%"))
print(dumped.count())
dumped.display()

# COMMAND ----------

# MAGIC %md ## Statistics

# COMMAND ----------

#Customers with highest dump fractions
all_company = (inventory
                     .groupBy(col("warehouse_customer_name"))
                     .agg(f.sum("quantity").alias("tot_quantity")))
dumped_company = (dumped
                     .groupBy(col("warehouse_customer_name"))
                     .agg(f.sum("quantity").alias("dump_quantity"))
                     .join(all_company,on='warehouse_customer_name',how='left')
                     .withColumn("frac_dump", col("dump_quantity")/col("tot_quantity"))
                     .sort(col("frac_dump").desc()))
dumped_company.display()

# COMMAND ----------

dumped_df = dumped.toPandas()
dumped_df.avg_temperature.hist()

# COMMAND ----------

#Temperature bands with highest dump fractions
all_temp = (inventory
                     .groupBy(col("temp_category"))
                     .agg(f.sum("quantity").alias("tot_quantity")))
dumped_temp = (dumped
                     .groupBy(col("temp_category"))
                     .agg(f.sum("quantity").alias("dump_quantity"))
                     .join(all_temp,on='temp_category',how='left')
                     .withColumn("frac_dump", col("dump_quantity")/col("tot_quantity"))
                     .sort(col("frac_dump").desc()))
dumped_temp.display()

# COMMAND ----------

print(f"Fraction of dumped with a probe temperature = {dumped.select('avg_temperature').dropna().count()/dumped.count()}")
print(f"Fraction of total inventory with a probe temperature = {inventory.select('avg_temperature').dropna().count()/inventory.count()}")

# COMMAND ----------

#Mean dwell time of entire dataset vs dwell time of dumped goods
#Same with probe temp
dumped_mean = (dumped
                  .withColumn("dwell_quant", col("dwell_time")*col("quantity"))
                  .withColumn("temp_quant", col("avg_temperature")*col("quantity"))
                  .agg(f.sum("dwell_quant").alias("dwell_scale"),
                       f.sum("temp_quant").alias("temp_scale"),
                       f.sum("quantity").alias("tot_quantity"))
                  .withColumn("mean_dwell", col("dwell_scale")/col("tot_quantity"))
                  .withColumn("mean_temp", col("temp_scale")/col("tot_quantity")))
print("Mean dwell time and temp of dumped goods:")
dumped_mean.select("mean_dwell","mean_temp").display()

# COMMAND ----------

#Mean dwell time of entire dataset vs dwell time of dumped goods
#Same with probe temp
tot_mean = (inventory
                  .withColumn("dwell_quant", col("dwell_time")*col("quantity"))
                  .withColumn("temp_quant", col("avg_temperature")*col("quantity"))
                  .agg(f.sum("dwell_quant").alias("dwell_scale"),      
                       f.sum("temp_quant").alias("temp_scale"),
                       f.sum("quantity").alias("tot_quantity"))
                  .withColumn("mean_dwell", col("dwell_scale")/col("tot_quantity"))
                  .withColumn("mean_temp", col("temp_scale")/col("tot_quantity")))
print("Mean dwell time and temp of all goods:")
tot_mean.select("mean_dwell","mean_temp").display()
mean_dwell = tot_mean.select("mean_dwell").collect()[0][0]

# COMMAND ----------

#Weighted std of dwell time
import math
tot_std = inventory.select("dwell_time","quantity").dropna().toPandas()
dwells = tot_std.dwell_time.to_numpy()
weights = tot_std.quantity.to_numpy()
mean_dwell_arr = np.ones(dwells.shape)*mean_dwell
dwell_var = np.average((dwells-mean_dwell_arr)**2,weights=weights)
print(math.sqrt(dwell_var))

# COMMAND ----------

# MAGIC %md ## Conclusions
# MAGIC The dwell time for the total inventory is 31 +/- 116. Therefore, the dwell time is not significantly different for dumped goods than all goods. Additionally, the probe temps are about the same between the two groups. There is a slightly larger fraction missing a probe temp that are dumped but I'm not sure what conclusions can be drawn from this. Overall, I do think it is interesting to report to the UWs what fraction are dumped, but I would like to follow up with a Lineage SME to understand exactly what this indicates. For now, the UWs should use this information very cautiously. It does not necessarily imply temperature abuse and more likely implies poor supply chain management by the customer (e.g., goods are dumped because they are expired or an excess was shipped). But, again, there isn't anything in the data that shows this difinitively.

# COMMAND ----------

# MAGIC %md #Returned

# COMMAND ----------

returned = inventory.filter(f.lower(col("destination_location_name")).like("%return%") | 
                            f.lower(col("destination_location_code")).like("%return%") | 
                          f.lower(col("outbound_sales_order_number")).like("%return%") |
                          f.lower(col("destination_address_line1")).like("%return%"))

# COMMAND ----------

print(returned.count())
returned.display()

# COMMAND ----------

# MAGIC %md ## Statistics

# COMMAND ----------

#Customers with highest returned fractions
all_company = (inventory
                     .groupBy(col("warehouse_customer_name"))
                     .agg(f.sum("quantity").alias("tot_quantity")))
returned_company = (returned
                     .groupBy(col("warehouse_customer_name"))
                     .agg(f.sum("quantity").alias("return_quantity"))
                     .join(all_company,on='warehouse_customer_name',how='left')
                     .withColumn("frac_return", col("return_quantity")/col("tot_quantity"))
                     .sort(col("frac_return").desc()))
returned_company.display()

# COMMAND ----------

#Temperature bands with highest dump fractions
all_temp = (inventory
                     .groupBy(col("temp_category"))
                     .agg(f.sum("quantity").alias("tot_quantity")))
returned_temp = (returned
                     .groupBy(col("temp_category"))
                     .agg(f.sum("quantity").alias("return_quantity"))
                     .join(all_temp,on='temp_category',how='left')
                     .withColumn("frac_return", col("return_quantity")/col("tot_quantity"))
                     .sort(col("frac_return").desc()))
returned_temp.display()

# COMMAND ----------

print(f"Fraction of returned with a probe temperature = {returned.select('avg_temperature').dropna().count()/returned.count()}")
print(f"Fraction of total inventory with a probe temperature = {inventory.select('avg_temperature').dropna().count()/inventory.count()}")

# COMMAND ----------

#Mean dwell time of entire dataset vs dwell time of returned goods
#Same with probe temp
returned_mean = (returned
                  .withColumn("dwell_quant", col("dwell_time")*col("quantity"))
                  .withColumn("temp_quant", col("avg_temperature")*col("quantity"))
                  .agg(f.sum("dwell_quant").alias("dwell_scale"),
                       f.sum("temp_quant").alias("temp_scale"),
                       f.sum("quantity").alias("tot_quantity"))
                  .withColumn("mean_dwell", col("dwell_scale")/col("tot_quantity"))
                  .withColumn("mean_temp", col("temp_scale")/col("tot_quantity")))
print("Mean dwell time and temp of returned goods:")
returned_mean.select("mean_dwell","mean_temp").display()

# COMMAND ----------

#Mean dwell time of entire dataset vs dwell time of returned goods
#Same with probe temp
tot_mean = (inventory
                  .withColumn("dwell_quant", col("dwell_time")*col("quantity"))
                  .withColumn("temp_quant", col("avg_temperature")*col("quantity"))
                  .agg(f.sum("dwell_quant").alias("dwell_scale"),      
                       f.sum("temp_quant").alias("temp_scale"),
                       f.sum("quantity").alias("tot_quantity"))
                  .withColumn("mean_dwell", col("dwell_scale")/col("tot_quantity"))
                  .withColumn("mean_temp", col("temp_scale")/col("tot_quantity")))
print("Mean dwell time and temp of all goods:")
tot_mean.select("mean_dwell","mean_temp").display()
mean_dwell = tot_mean.select("mean_dwell").collect()[0][0]

# COMMAND ----------

#Weighted std of dwell time
import math
tot_std = inventory.select("dwell_time","quantity").dropna().toPandas()
dwells = tot_std.dwell_time.to_numpy()
weights = tot_std.quantity.to_numpy()
mean_dwell_arr = np.ones(dwells.shape)*mean_dwell
dwell_var = np.average((dwells-mean_dwell_arr)**2,weights=weights)
print(math.sqrt(dwell_var))

# COMMAND ----------

# MAGIC %md ## Conclusions
# MAGIC Again, no significant differenced between the returned goods and the overall goods. Would also need to follow up with a SME about these.

# COMMAND ----------

# MAGIC %md # Combined

# COMMAND ----------

dumped_tojoin = (dumped
                    .select('id')
                    .withColumn('returned',lit(1)))
returned_tojoin = (returned
                      .select('id')
                      .withColumn('returned',lit(1)))
inv_loss = (inventory
               .join(dumped_tojoin,on='id',how='left')
               .join(returned_tojoin, on='id',how='left')).cache()

# COMMAND ----------

inv_loss.display()

# COMMAND ----------

print(f"Fraction of total pallets that are dumped = {inv_loss.filter(col('dumped')==1).agg(f.sum(col('quantity'))).collect()[0][0]/inv_loss.agg(f.sum(col('quantity'))).collect()[0][0]}")
print(f"Fraction of total pallets that are returned = {(inv_loss.filter(col('returned')==1).agg(f.sum(col('quantity'))).collect())[0][0]/inv_loss.agg(f.sum(col('quantity'))).collect()[0][0]}")

# COMMAND ----------


