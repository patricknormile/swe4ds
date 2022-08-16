# Databricks notebook source
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# COMMAND ----------

#load in shipments
gh_ship_df = spark.sql('''
    select 
        s.company_name,
        s.id,
        s.name,
        s.description,
        s.start_date_time,
        s.end_date_time,
        s.company_id,
        s.goods,
        s.goods_category_cleaned,
        s.origin,
        s.origin_country,
        s.destination,
        s.destination_country,
        s.conveyance_1,
        s.conveyance_2,
        s.stopped_by_gateway,
        s.auto_generated,
        sd.device_id,
        d.device_id_short,
        db.model
    from dev_silver.shipment s
    join dev_silver.company_gh cgh on cgh.id = s.company_id
    join dev_silver.shipment_device sd on sd.shipment_id = s.id
    join dev_silver.device d on d.id = sd.device_id
    join dev_silver.device_batch db on db.id = d.batch_id
''')
gh_ship_df = gh_ship_df.toPandas()

# COMMAND ----------

#load in device container mapping
dc_mapping = spark.sql('''
    select 
        d.id as device_id,
        dc.associated_at,
        dc.disassociated_at,
        cnt.id as cnt_id,
        cnt.type,
        cnt.type_normalized
    from dev_silver.device d
    join dev_silver.device_container dc on dc.device_id = d.id
    join dev_silver.container cnt on cnt.id = dc.container_id
''')
dc_mapping = dc_mapping.toPandas()

# COMMAND ----------

# MAGIC %md Go through each shipment/device and find it's association at the time

# COMMAND ----------


for idx,row in gh_ship_df.iterrows():
    device_assc = dc_mapping[(dc_mapping.device_id == row.device_id) & 
                             (dc_mapping.associated_at <= row.start_date_time) & 
                             ((dc_mapping.disassociated_at.isna()) | (dc_mapping.disassociated_at > row.start_date_time))]
    if len(device_assc) == 1:
        gh_ship_df.loc[idx,'cnt_id'] = device_assc.cnt_id.values[0]
        gh_ship_df.loc[idx,'type'] = device_assc.type.values[0]
        gh_ship_df.loc[idx,'type_normalized'] = device_assc.type_normalized.values[0]
    elif len(device_assc) == 0:
        gh_ship_df.loc[idx,'cnt_id'] = 'no_assc'
        gh_ship_df.loc[idx,'type'] = 'no_assc'
        gh_ship_df.loc[idx,'type_normalized'] = 'no_assc'
    else:
        gh_ship_df.loc[idx,'cnt_id'] = 'multi_assc'
        gh_ship_df.loc[idx,'type'] = 'multi_assc'
        gh_ship_df.loc[idx,'type_normalized'] = 'multi_assc'
    

# COMMAND ----------

#how many we got?
#may be larger now than when i made it
print('n shipments:',len(gh_ship_df))

# COMMAND ----------

gh_ship_df.type.value_counts()

# COMMAND ----------

gh_ship_df.type_normalized.value_counts()

# COMMAND ----------

# MAGIC %md These companies are all ones I've been lead to believe aren't doing routine monitoring, but largely shipping internationally.

# COMMAND ----------

bad_companies = ['PFSCM','RGE Compound','International Medical Corps','Hologic','Inter-Trade Ltd','International Medical Corps - Yemen','International SOS']
gh_ship_df = gh_ship_df[~gh_ship_df.company_name.isin(bad_companies)]
gh_ship_df = gh_ship_df[gh_ship_df.company_name.notnull()]

# COMMAND ----------

gh_ship_df.shape

# COMMAND ----------

# MAGIC %md Now remove all test shipments, or at least try to

# COMMAND ----------

gh_ship_df = gh_ship_df[(~gh_ship_df.name.astype('str').str.lower().str.match('.*test.*')) &
                        (~gh_ship_df.description.astype('str').str.lower().str.match('.*test.*')) & 
                        (~gh_ship_df.goods.astype('str').str.lower().str.match('.*test.*'))]

# COMMAND ----------

gh_ship_df.shape

# COMMAND ----------

gh_ship_df.type.value_counts()

# COMMAND ----------

# MAGIC %md Not that many with more than one device

# COMMAND ----------

agged = gh_ship_df.groupby('id',as_index=False).agg({
    'company_name':lambda x:x.values[0],
    'device_id':'count'
})
print(agged.shape)
print(agged[agged.device_id > 1].shape)

# COMMAND ----------

agged.device_id.value_counts()

# COMMAND ----------

gh_ship_df['length'] = gh_ship_df.end_date_time - gh_ship_df.start_date_time

# COMMAND ----------

gh_ship_df.sample(5)

# COMMAND ----------

# MAGIC %md Load in our TS data

# COMMAND ----------

gh_ts_df = spark.sql(f'''
    select 
        dtt.device_id,
        dtt.date_time,
        dtt.temperature
    from dev_silver.device_temp_time dtt
    where dtt.device_id in ({str(list(gh_ship_df.device_id.unique()))[1:-1]})
    and dtt.temperature is not null
''')
gh_ts_df = gh_ts_df.toPandas()

# COMMAND ----------

#quickly get rid of bad balues
gh_ts_df = gh_ts_df[gh_ts_df.date_time > '2010-01-01 00:00:00']

# COMMAND ----------

def plot_shipment(ts_df,row,n_days):
    
    print(row)
    curr_ts = ts_df[ts_df.device_id == row.device_id]
    curr_ts = curr_ts[(curr_ts.date_time >= (row.start_date_time - pd.Timedelta(2*60,'min'))) & 
                      (curr_ts.date_time <= (row.start_date_time + pd.Timedelta(24*60*n_days,'min')))]
    curr_ts = curr_ts.sort_values('date_time').set_index('date_time')

    fig, ax = plt.subplots(figsize=(8,4))
    curr_ts.temperature.plot()
    plt.axvline(x=row.start_date_time,
                color='g')
    #only plot the end time if it's within three days of the start, very conservative
    if row.end_date_time <= (row.start_date_time + pd.Timedelta(24*60*3,'min')):
        plt.axvline(x=row.end_date_time,
                    color='r')
    plt.show()

# COMMAND ----------

gh_ship_df = gh_ship_df.reset_index(drop=True)

# COMMAND ----------

# MAGIC %md Now let's start inspecting our big ones

# COMMAND ----------

gh_ship_df.company_name.value_counts()

# COMMAND ----------

print(gh_ship_df[(gh_ship_df.company_name != "Ministère de la Santé et de l'Action Sociale du Sénégal")].type_normalized.value_counts())

# COMMAND ----------

print(gh_ship_df[(gh_ship_df.company_name == "Ministère de la Santé et de l'Action Sociale du Sénégal")].type_normalized.value_counts())

# COMMAND ----------

gh_ship_df[gh_ship_df.company_name == 'PATH'].type.value_counts()

# COMMAND ----------

# MAGIC %md #Determine what containers to cut
# MAGIC Here I just went through all container types and looked a sample of shipments to confirm whether or not I could chuck them out as nearly never containing shipments.
# MAGIC In the end, I only kept those associated with carriers, cold boxes, 'standard', or no association.

# COMMAND ----------

sample = gh_ship_df[gh_ship_df.type_normalized == 'standard'].sample(5, random_state=45)
sample

# COMMAND ----------

plot_shipment(ts_df=gh_ts_df,row=gh_ship_df.iloc[1134],n_days=5)

# COMMAND ----------

trimmed_gh_ship_df = gh_ship_df[gh_ship_df.type_normalized.isin(['carrier','coldbox','no_assc','standard'])]

# COMMAND ----------

# trimmed_gh_ship_df.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/gh/trimmed_shipments.p')

# COMMAND ----------

# gh_ts_df.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/gh/shipment_ts.p')

# COMMAND ----------


