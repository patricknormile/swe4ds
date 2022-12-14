# Databricks notebook source
# MAGIC %md # Curia shipments
# MAGIC Ed would like the transit value by destination.

# COMMAND ----------

# MAGIC %pip install openpyxl

# COMMAND ----------

import pandas as pd
df = pd.read_excel("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/insurance_data/curia_cargo/2022_12_CARG_EXP___Curia_cargo_shipment_data_summarized___UPDATED_9_19_22.xlsx",sheet_name='All',dtype={'Month':str, 'Business Unit':str, 'Company Code':str, 'Customer Name':str,
       'Parent Name':str, 'Ship To State':str, 'Country of Delivery':str,
       'Continent of Delivery':str, 'Country of Invoice':str, '605':float, '606':float})

# COMMAND ----------

df.columns

# COMMAND ----------

cols = [i.replace(' ','_') for i in df.columns]
df.columns = cols
print(cols)

df_towrite = spark.createDataFrame(df)

# COMMAND ----------

# Upload to dbt
dbutils.widgets.dropdown('Rewrite table','n',['n','y'])
redo = dbutils.widgets.get('Rewrite table')=='y'
if redo : 
    tbl_name = "prod_bronze.curia_cargo_shipments"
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

df.head(10)

# COMMAND ----------

#Manually fix some values
df.loc[df['Ship To State'].isin(['(Blank)', 'United States of America','(blank)']), 'Ship To State'] = None
df.loc[df['Ship To State']=='New York', 'Ship To State'] = 'NY'
df.loc[df['Ship To State']=='Texas', 'Ship To State'] = 'TX'        
df.loc[df['Ship To State']=='Missoula', 'Ship To State'] = 'MT'        
df.loc[df['Ship To State']=='Indiana', 'Ship To State'] = 'IN'        

# COMMAND ----------

#Value by state
value = df[df['Country of Delivery']=='United States'].groupby("Ship To State").sum().reset_index().sort_values(by='605',ascending=False)
count = df[df['Country of Delivery']=='United States'].groupby("Ship To State").count().reset_index()
count = count[['Ship To State','Customer Name']].rename(columns={'Customer Name':'n_shipments'})

# COMMAND ----------

count

# COMMAND ----------

#Value by Continent
value = df.groupby(["Continent of Delivery","Company Code"]).sum().reset_index().sort_values(by='605',ascending=False)
value = value.rename(columns={'605':'value'}).drop(columns=['606'])
count = df.groupby(["Company Code","Continent of Delivery"]).count().reset_index()
count = count[['Continent of Delivery','Customer Name',"Company Code"]].rename(columns={'Customer Name':'n_shipments'})
combo = value.merge(count,on=['Continent of Delivery',"Company Code"])
combo.rename(columns={'Company Code':'Shipping Site'})
combo['avg_value'] = combo.value/combo.n_shipments

#Add back in company names
company_dict = df.drop_duplicates(subset=["Customer Name","Company Code"])
company_dict = dict(zip(company_dict['Company Code'],company_dict['Customer Name']))
combo['Customer Name'] = combo['Company Code'].map(company_dict)

# COMMAND ----------

combo

# COMMAND ----------

combo.pivot(index='Company Code', columns="Continent of Delivery",values='avg_value').to_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/insurance_data/curia_cargo/avg_shipments_per_ContinentCustomer.csv")

# COMMAND ----------

combo.pivot(index='Company Code', columns="Continent of Delivery",values='n_shipments').to_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/insurance_data/curia_cargo/n_shipments_per_ContinentCustomer.csv")

# COMMAND ----------


