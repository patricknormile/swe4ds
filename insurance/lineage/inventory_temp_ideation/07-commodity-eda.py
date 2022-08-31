# Databricks notebook source
# MAGIC %pip install googlesearch-python

# COMMAND ----------

# MAGIC %md #Product Codes
# MAGIC Can we find a database of product codes to look up a more standardized food name? <br>
# MAGIC No luck so far. Found the UPC code for general mills mini pancakes and it's not the same format as the product code listed in the database.

# COMMAND ----------

# MAGIC %md ## USDA Ag Data Commons
# MAGIC https://data.nal.usda.gov/dataset/usda-branded-food-products-database

# COMMAND ----------

import pandas as pd

df = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/product_codes/Products.csv")

# COMMAND ----------

df.shape

# COMMAND ----------

df[df.gtin_upc=='112179000']

# COMMAND ----------

df.manufacturer.value_counts()

# COMMAND ----------

# MAGIC %md # NLP
# MAGIC Can we use NLP to translate the abbreviated commodities into real foods?
# MAGIC Can definitely use it to transalte individual commodities into categories.

# COMMAND ----------

# MAGIC %run "./lineage-config"

# COMMAND ----------

inventory = sqlContext.sql("select * from prod_bronze.lineage_inventory").cache()

# COMMAND ----------

inventory.display()

# COMMAND ----------

products = inventory.select("product_description","warehouse_customer_name", "product_code").toPandas()

# COMMAND ----------

# MAGIC %md - A lot of these products aren't even certain what they are. I can infer that "TUBS - MINT CHOCOLATE CHIP" is ice cream and therefore "TUBS - WILD & RECKLESS" is also ice cream, but that's very difficult for a machine to do. <br>
# MAGIC - Can get some luck googling the description along with the company name or just the description by itself. But then you'd have a new problem of picking out the correct google search result that's a food and translating that into a programatically useful category.

# COMMAND ----------

products.product_description.value_counts()[0:20]

# COMMAND ----------

len(products.product_description.unique())

# COMMAND ----------

products[products.product_description.str.contains("TUBS")].warehouse_customer_name.value_counts()

# COMMAND ----------

products.sample(20)

# COMMAND ----------

# MAGIC %md ## Google Search
# MAGIC Use top result to get the product long description.

# COMMAND ----------

from googlesearch import search

# COMMAND ----------

response = search("WAYNFRM CKN DRUMSTICK FR BLKCV", num_results=1)
for result in response:
    print(result)

# COMMAND ----------


