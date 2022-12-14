# Databricks notebook source
# MAGIC %md # Find insights for UW
# MAGIC **Ideas** <br>
# MAGIC - Volumes / values of good per origin location
# MAGIC - Volume per shipping line
# MAGIC - Time in transit
# MAGIC - Use notes column as evidence of claims?
# MAGIC - Claim rate per route / commodity

# COMMAND ----------

df = spark.sql("""
    select * from prod_bronze.phillips_food_marine_shipments
    """)
df = df.toPandas()

# COMMAND ----------

import pandas as pd
pd.options.display.max_columns=200

# COMMAND ----------

df.head()

# COMMAND ----------

print(df.Received_Date.min())
print(df.Received_Date.max())

# COMMAND ----------

# MAGIC %md # Risks

# COMMAND ----------

df.Notes.unique().tolist()

# COMMAND ----------

# MAGIC %md Per Ed, these all look like possible risks / some may have resulted in claims. But not definitiely claims. We'll treat them as indiciations of risky behavior.

# COMMAND ----------

df['risk'] = 0
df.loc[df.Notes.notna(), 'risk'] = 1

# COMMAND ----------

df.risk.value_counts()

# COMMAND ----------

# MAGIC %sql
# MAGIC with with_risks as (select *, 
# MAGIC 		case when isnotnull(Notes) then true
# MAGIC 			else false
# MAGIC 			end as risk
# MAGIC 		from prod_bronze.marine_cargo_shipments
# MAGIC ),
# MAGIC 
# MAGIC grouped as (
# MAGIC 	select received_year, shipping_line, count(Bill_of_Lading_Number) as n_shipments, 
# MAGIC 	sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC 	from with_risks
# MAGIC 	group by shipping_line, received_year
# MAGIC ),
# MAGIC 	
# MAGIC losses as (
# MAGIC 	select received_year, shipping_line, count(Bill_of_Lading_Number) as n_shipments, 
# MAGIC 	sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC 	from with_risks
# MAGIC 	where risk is true
# MAGIC 	group by shipping_line, received_year
# MAGIC )
# MAGIC 
# MAGIC select 
# MAGIC grouped.received_year, 
# MAGIC grouped.shipping_line, 
# MAGIC coalesce(losses.n_shipments,0) as shipments_atrisk, 
# MAGIC coalesce(losses.n_shipments/grouped.n_shipments,0) as frac_shipments_atrisk, 
# MAGIC coalesce(losses.total_value,0) as value_atrisk, 
# MAGIC coalesce(losses.total_value/grouped.total_value,0) as frac_value_atrisk
# MAGIC from grouped 
# MAGIC left join losses
# MAGIC 	on grouped.shipping_line = losses.shipping_line
# MAGIC 	and grouped.received_year = losses.received_year
# MAGIC order by grouped.received_year, frac_value_atrisk desc

# COMMAND ----------

# MAGIC %sql 
# MAGIC with with_risks as (select *, 
# MAGIC 		case when isnotnull(Notes) then true
# MAGIC 			else false
# MAGIC 			end as risk
# MAGIC 		from prod_bronze.marine_cargo_shipments
# MAGIC ),
# MAGIC 
# MAGIC grouped as (
# MAGIC 	select received_year, product, Corporate_Entity as origin_country,  count(Bill_of_Lading_Number) as n_shipments, 
# MAGIC 	sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC 	from with_risks
# MAGIC 	group by received_year, product, Corporate_Entity
# MAGIC ),
# MAGIC 	
# MAGIC losses as (
# MAGIC 	select received_year, product, Corporate_Entity as origin_country,  count(Bill_of_Lading_Number) as n_shipments, 
# MAGIC 	sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC 	from with_risks
# MAGIC 	where risk is true
# MAGIC 	group by received_year, product, Corporate_Entity 
# MAGIC )
# MAGIC 
# MAGIC select 
# MAGIC grouped.received_year, 
# MAGIC grouped.product,
# MAGIC grouped.origin_country,
# MAGIC coalesce(losses.n_shipments,0) as shipments_atrisk, 
# MAGIC coalesce(losses.n_shipments/grouped.n_shipments,0) as frac_shipments_atrisk, 
# MAGIC coalesce(losses.total_value,0) as value_atrisk, 
# MAGIC coalesce(losses.total_value/grouped.total_value,0) as frac_value_atrisk
# MAGIC from grouped 
# MAGIC left join losses
# MAGIC 	on grouped.product = losses.product
# MAGIC 	and grouped.origin_country = losses.origin_country
# MAGIC 	and grouped.received_year = losses.received_year
# MAGIC order by grouped.received_year, frac_value_atrisk desc

# COMMAND ----------

# MAGIC %sql
# MAGIC with with_risks as (select *, 
# MAGIC 		case when isnotnull(Notes) then true
# MAGIC 			else false
# MAGIC 			end as risk
# MAGIC 		from prod_bronze.marine_cargo_shipments
# MAGIC ),
# MAGIC 
# MAGIC grouped as (
# MAGIC 	select received_year,  Corporate_Entity as origin_country,  count(Bill_of_Lading_Number) as n_shipments, 
# MAGIC 	sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC 	from with_risks
# MAGIC 	group by received_year,  Corporate_Entity
# MAGIC ),
# MAGIC 	
# MAGIC losses as (
# MAGIC 	select received_year,  Corporate_Entity as origin_country,  count(Bill_of_Lading_Number) as n_shipments, 
# MAGIC 	sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC 	from with_risks
# MAGIC 	where risk is true
# MAGIC 	group by received_year,  Corporate_Entity 
# MAGIC )
# MAGIC 
# MAGIC select 
# MAGIC grouped.received_year, 
# MAGIC grouped.origin_country,
# MAGIC coalesce(losses.n_shipments,0) as shipments_atrisk, 
# MAGIC coalesce(losses.n_shipments/grouped.n_shipments,0) as frac_shipments_atrisk, 
# MAGIC coalesce(losses.total_value,0) as value_atrisk, 
# MAGIC coalesce(losses.total_value/grouped.total_value,0) as frac_value_atrisk
# MAGIC from grouped 
# MAGIC left join losses
# MAGIC 	on grouped.origin_country = losses.origin_country
# MAGIC 	and grouped.received_year = losses.received_year
# MAGIC order by grouped.received_year, frac_value_atrisk desc

# COMMAND ----------

# MAGIC %sql 
# MAGIC with with_risks as (select *, 
# MAGIC 		case when isnotnull(Notes) then true
# MAGIC 			else false
# MAGIC 			end as risk
# MAGIC 		from prod_bronze.marine_cargo_shipments
# MAGIC ),
# MAGIC 
# MAGIC grouped as (
# MAGIC 	select received_year, product, temperature,  count(Bill_of_Lading_Number) as n_shipments, 
# MAGIC 	sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC 	from with_risks
# MAGIC 	group by received_year,  product, temperature
# MAGIC ),
# MAGIC 	
# MAGIC losses as (
# MAGIC 	select received_year,  product, temperature,  count(Bill_of_Lading_Number) as n_shipments, 
# MAGIC 	sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC 	from with_risks
# MAGIC 	where risk is true
# MAGIC 	group by received_year,   product, temperature
# MAGIC )
# MAGIC 
# MAGIC select 
# MAGIC grouped.received_year, 
# MAGIC grouped.product,
# MAGIC grouped.temperature,
# MAGIC coalesce(losses.n_shipments,0) as shipments_atrisk, 
# MAGIC coalesce(losses.n_shipments/grouped.n_shipments,0) as frac_shipments_atrisk, 
# MAGIC coalesce(losses.total_value,0) as value_atrisk, 
# MAGIC coalesce(losses.total_value/grouped.total_value,0) as frac_value_atrisk
# MAGIC from grouped 
# MAGIC left join losses
# MAGIC 	on grouped.product = losses.product
# MAGIC 	and grouped.temperature = losses.temperature
# MAGIC 	and grouped.received_year = losses.received_year
# MAGIC order by grouped.received_year, frac_value_atrisk desc

# COMMAND ----------

# MAGIC %sql
# MAGIC with with_risks as (select *, 
# MAGIC 		case when isnotnull(Notes) then true
# MAGIC 			else false
# MAGIC 			end as risk
# MAGIC 		from prod_bronze.marine_cargo_shipments
# MAGIC ),
# MAGIC 
# MAGIC grouped as (
# MAGIC 	select received_year, product, count(Bill_of_Lading_Number) as n_shipments, 
# MAGIC 	sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC 	from with_risks
# MAGIC 	group by received_year,  product
# MAGIC ),
# MAGIC 	
# MAGIC losses as (
# MAGIC 	select received_year,  product,  count(Bill_of_Lading_Number) as n_shipments, 
# MAGIC 	sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC 	from with_risks
# MAGIC 	where risk is true
# MAGIC 	group by received_year,   product
# MAGIC 	)
# MAGIC 	
# MAGIC select 
# MAGIC grouped.received_year, 
# MAGIC grouped.product,
# MAGIC coalesce(losses.n_shipments,0) as shipments_atrisk, 
# MAGIC coalesce(losses.n_shipments/grouped.n_shipments,0) as frac_shipments_atrisk, 
# MAGIC coalesce(losses.total_value,0) as value_atrisk, 
# MAGIC coalesce(losses.total_value/grouped.total_value,0) as frac_value_atrisk
# MAGIC from grouped 
# MAGIC left join losses
# MAGIC 	on grouped.product = losses.product
# MAGIC 	and grouped.received_year = losses.received_year
# MAGIC order by grouped.received_year, frac_value_atrisk desc

# COMMAND ----------

# MAGIC %sql
# MAGIC with with_risks as (select *, 
# MAGIC 		case when isnotnull(Notes) then true
# MAGIC 			else false
# MAGIC 			end as risk
# MAGIC 		from prod_bronze.marine_cargo_shipments
# MAGIC ),
# MAGIC 
# MAGIC grouped as (
# MAGIC 	select received_year, temperature, count(Bill_of_Lading_Number) as n_shipments, 
# MAGIC 	sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC 	from with_risks
# MAGIC 	group by received_year,  temperature
# MAGIC ),
# MAGIC 	
# MAGIC losses as (
# MAGIC 	select received_year, temperature,  count(Bill_of_Lading_Number) as n_shipments, 
# MAGIC 	sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC 	from with_risks
# MAGIC 	where risk is true
# MAGIC 	group by received_year,  temperature
# MAGIC 	)
# MAGIC 	
# MAGIC select 
# MAGIC grouped.received_year, 
# MAGIC grouped.temperature,
# MAGIC coalesce(losses.n_shipments,0) as shipments_atrisk, 
# MAGIC coalesce(losses.n_shipments/grouped.n_shipments,0) as frac_shipments_atrisk, 
# MAGIC coalesce(losses.total_value,0) as value_atrisk, 
# MAGIC coalesce(losses.total_value/grouped.total_value,0) as frac_value_atrisk
# MAGIC from grouped 
# MAGIC left join losses
# MAGIC 	on grouped.temperature = losses.temperature
# MAGIC 	and grouped.received_year = losses.received_year
# MAGIC order by grouped.received_year, frac_value_atrisk desc

# COMMAND ----------

# MAGIC %md ## Conclusions
# MAGIC - Shipping line seems to be a big indicator of risk. Evergreen, MSC, COSCO all have high risk rates.
# MAGIC - Nothing special visible for country of origin. Basically every country has some risk.
# MAGIC - Dry goods are notably riskier than other temperature classes. Weird. Might not be significant though because the volume of dry goods is very low.

# COMMAND ----------

# MAGIC %md # Volumes

# COMMAND ----------

# MAGIC %sql 
# MAGIC select received_year, product, Corporate_Entity as origin_country, 
# MAGIC count(Bill_of_Lading_Number) as n_shipments, sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC from 
# MAGIC prod_bronze.marine_cargo_shipments
# MAGIC group by product, Corporate_Entity, received_year
# MAGIC order by received_year, n_shipments desc

# COMMAND ----------

# MAGIC %sql 
# MAGIC select received_year, shipping_line, count(Bill_of_Lading_Number) as n_shipments, sum(Total_Container_Wght_LBS) as total_weight, sum(invoice_total) as total_value
# MAGIC from 
# MAGIC prod_bronze.marine_cargo_shipments
# MAGIC group by shipping_line, received_year
# MAGIC order by received_year, n_shipments desc

# COMMAND ----------

# MAGIC %md # Shipment Times

# COMMAND ----------


