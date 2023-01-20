# Databricks notebook source
# MAGIC %md #Dataset provided for UW
# MAGIC <a href="https://docs.google.com/spreadsheets/d/14rieejp-zaMzVpGlhAy-fE7AYiPUUTiJ/edit?usp=sharing&ouid=109446331122486084223&rtpof=true&sd=true">Dataset</a>, <a href="https://docs.google.com/spreadsheets/d/1NbTGHkGO7uHwM5z0LLQsZSAgPelTzNyI/edit?usp=sharing&ouid=109446331122486084223&rtpof=true&sd=true">fact sheet</a>
# MAGIC <br>
# MAGIC Contains container numbers, seafood products (tuna, crab), shipped and arrival dates, BOL, possible rejection info, carrier

# COMMAND ----------

# MAGIC %pip install openpyxl

# COMMAND ----------

import pandas as pd
df = pd.read_excel("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/insurance_data/Marine_Cargo_Container_Database__1_.xlsx",sheet_name='database for insurance 21 22', header=2)

# COMMAND ----------

df.head()

# COMMAND ----------

df.shape

# COMMAND ----------

cols = [i.replace(' ','_') for i in df.columns]
df.columns = cols
print(cols)

# COMMAND ----------

df_towrite = spark.createDataFrame(df[['attachments', 'Title', 'Customs_Entry_Number', 'Container_Number', 'Container_Seal', 'Bill_of_Lading_Number', 'Size', 'Product', 'Status', 'Due_Week_Ending', 'Discharge_Date', 'Scheduled_Date', 'Received_Date', 'Carrier', 'Confirmed', 'Contact', 'Shipping_Line', 'Temperature', 'Sailing_Date', 'Origin_Port', 'Destination_Port', 'Vessel', 'Invoice_Number', 'Invoice_Total', 'Paperwork_Rec_Date', 'Corporate_Entity', 'Notes', 'Deliver_To', 'Total_Container_Wght_LBS', 'Received_Year']])

# COMMAND ----------

dbutils.widgets.dropdown('Rewrite table','n',['n','y'])
redo = dbutils.widgets.get('Rewrite table')=='y'
if redo:
    tbl_name = "parsyl.prod_bronze.phillips_food_marine_shipments"
    (df_towrite
     .write
     .format('delta')
     .mode('overwrite')
     .option("overwriteSchema", "true")
     .option('header','true')
     .saveAsTable(tbl_name)
    )
    print(f"saved {tbl_name}")


# COMMAND ----------


