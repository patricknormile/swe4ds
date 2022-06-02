# Databricks notebook source
import pandas as pd
import numpy as np
import stumpy
import matplotlib.pyplot as plt

# COMMAND ----------

# MAGIC %md # Non-GH EDA

# COMMAND ----------

#load in data
non_gh_ship_df = spark.sql('''
    with non_gh_c_ids as (
    select c.id,c.name
        from dev_silver.company c
        where c.id not in (
            select ghc.id from dev_silver.company_gh ghc
        )
        order by c.name desc
    )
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
        s.stopped_by_gateway
    from dev_silver.shipment s
    right join non_gh_c_ids on non_gh_c_ids.id = s.company_id
''')
non_gh_ship_df = non_gh_ship_df.toPandas()

# COMMAND ----------

#some cleanin
non_gh_ship_df = non_gh_ship_df[non_gh_ship_df.company_id.notnull()]

# COMMAND ----------

non_gh_ship_df['stopped_by_gateway'] = non_gh_ship_df['stopped_by_gateway'].fillna(False)

# COMMAND ----------

non_gh_ship_df['length'] = non_gh_ship_df.end_date_time - non_gh_ship_df.start_date_time

# COMMAND ----------

#get shipment device mapping
device_mapping = spark.sql('''
    select 
        sd.*
    from dev_silver.shipment_device sd
''')
device_mapping = device_mapping.toPandas()

# COMMAND ----------

sh_device = pd.merge(non_gh_ship_df,device_mapping,left_on='id',right_on='shipment_id')

# COMMAND ----------

#code to translate from device ID to device type
#we really should put this in the data stack
def manuf_and_rev_to_trek_type(manuf, hw_rev):
    if manuf is 1 and hw_rev is 0:
        return 'Trek Pro 1.0'
    elif manuf is 2 and hw_rev is 1:
        return 'Trek Pro 1.1'
    elif manuf is 0 and hw_rev is 1:
        return 'Trek Mini'
    elif manuf is 2 and hw_rev is 2:
        return 'Trek Pro 1.1'
    elif manuf is 0 and hw_rev is 3:
        return 'Trek Mini'
    elif manuf is 0 and hw_rev is 4:
        return 'Trek Mini'
    elif manuf is 0 and hw_rev is 5:
        return 'Trek Tab (sticker prototype)'
    elif manuf is 2 and hw_rev is 3:
        return 'Trek Mini'
    elif manuf is 3 and hw_rev is 0:
        return 'Trek Tab (prototype)'
    elif manuf is 0 and hw_rev is 6:
        return 'Trek Tab (engineering prototype)'
    elif manuf is 3 and hw_rev is 1:
        return 'Trek Tab'
    elif manuf is 3 and hw_rev is 2:
        return 'Trek Tab'
    elif manuf is 3 and hw_rev is 3:
        return 'Trek Pro 1.2'
    elif manuf is 0 and hw_rev is 7:
        return 'Trek Tab (Made in USA)'
    else:
        return 'Trek Unknown'

def trek_id_to_type(trek_id):
    try:
        id_int = int(trek_id, 16)
    except TypeError:
        id_int = trek_id

    id_int_copy = id_int
    unique = id_int & 0x7FFFF   # 19 bits
    id_int >>= 19
    batch = id_int & 0x1F       # 5 bits
    id_int >>= 5
    hw_rev = id_int & 0x1F      # 5 bits
    id_int >>= 5
    manuf = id_int & 0x7        # 3 bits
    return(manuf_and_rev_to_trek_type(manuf, hw_rev))

# COMMAND ----------

#get our device types
sh_device['trek_type'] = sh_device.device_id.apply(trek_id_to_type)

# COMMAND ----------

#split em out
pro_sh_df = sh_device[sh_device.trek_type.str.match('.*Pro.*')]
tab_sh_df = sh_device[~sh_device.trek_type.str.match('.*Pro.*')]

# COMMAND ----------

#label the ones stopped by a gateway
tab_sh_df['stopped_flag'] = np.where(tab_sh_df.stopped_by_gateway,1,0)

# COMMAND ----------

#see how many individual shipments we have stopped by gateway, and if any have some devices stopped by a gateway and some not
tab_by_ship = tab_sh_df.groupby('id',as_index=False).agg({
    'company_name':lambda x:x.values[0],
    'device_id':'count',
    'stopped_flag':lambda x:x.astype('int').mean()
})
tab_by_ship.stopped_flag.value_counts()
#all good

# COMMAND ----------

# MAGIC %md #Looking for a labeled dataset
# MAGIC Here we're trying to see if we can use stopped by gateway shipments as a labeled dataset, so we go through the biggest companies
# MAGIC Eventually we realize that they're pretty good but require some hand correction

# COMMAND ----------

#let's go company by company for the big ones and see how they look
tab_by_ship[tab_by_ship.stopped_flag == 1][['company_name']].value_counts().head(10)

# COMMAND ----------

#get device data for ten shipments each for top five companies and load their ts data
all_device_ids = []
for cmp in tab_by_ship[tab_by_ship.stopped_flag == 1]['company_name'].value_counts().index[:5]:
    cmp_shipments = tab_sh_df[tab_sh_df.company_name == cmp].sort_values('id')
    cmp_device_ids = list(cmp_shipments[cmp_shipments.id.isin(cmp_shipments.id.unique()[:10])].device_id.unique())
    all_device_ids += cmp_device_ids


# COMMAND ----------

test_ts= spark.sql(f'''
    select 
        dtt.device_id,
        dtt.date_time,
        dtt.temperature
    from dev_silver.device_temp_time dtt
    where dtt.device_id in ({str(all_device_ids)[1:-1]})
    and dtt.temperature is not null
''')
test_ts = test_ts.toPandas()

# COMMAND ----------

test_ts.device_id.nunique()

# COMMAND ----------

tab_by_ship[tab_by_ship.stopped_flag == 1]['company_name'].value_counts().index[:5]

# COMMAND ----------

#only ultco and restaurant depot good
for cmp in tab_by_ship[tab_by_ship.stopped_flag == 1]['company_name'].value_counts().index[:5]:
    print(cmp)
    cmp_shipments = tab_sh_df[tab_sh_df.company_name == cmp].sort_values('id')
    cmp_shipments = cmp_shipments[cmp_shipments.id.isin(cmp_shipments.id.unique()[:10])]
    for shipment_id in cmp_shipments.id.unique():
        shipment_df = cmp_shipments[cmp_shipments.id == shipment_id]
        device_ids = shipment_df.device_id.unique()
        print('n devices:',len(device_ids))
        for d_id in device_ids:
            curr_ts = test_ts[test_ts.device_id == d_id]
            curr_ts = curr_ts.set_index('date_time')

            fig, ax = plt.subplots(figsize=(8,4))
            curr_ts.temperature.plot()
            plt.axvline(x=shipment_df.start_date_time.values[0],
                        color='g')
            plt.axvline(x=shipment_df.end_date_time.values[0],
                        color='g')
            plt.show()
        

# COMMAND ----------

#let's try the next five
all_device_ids = []
for cmp in tab_by_ship[tab_by_ship.stopped_flag == 1]['company_name'].value_counts().index[5:10]:
    cmp_shipments = tab_sh_df[tab_sh_df.company_name == cmp].sort_values('id')
    cmp_device_ids = list(cmp_shipments[cmp_shipments.id.isin(cmp_shipments.id.unique()[:10])].device_id.unique())
    all_device_ids += cmp_device_ids

test_ts= spark.sql(f'''
    select 
        dtt.device_id,
        dtt.date_time,
        dtt.temperature
    from dev_silver.device_temp_time dtt
    where dtt.device_id in ({str(all_device_ids)[1:-1]})
    and dtt.temperature is not null
''')
test_ts = test_ts.toPandas()

# COMMAND ----------

# 'Niceland','Asian Pacific','Samherji hf.','Acme Smoked Fish' also look alright
for cmp in tab_by_ship[tab_by_ship.stopped_flag == 1]['company_name'].value_counts().index[5:10]:
    print(cmp)
    cmp_shipments = tab_sh_df[tab_sh_df.company_name == cmp].sort_values('id')
    cmp_shipments = cmp_shipments[cmp_shipments.id.isin(cmp_shipments.id.unique()[:10])]
    for shipment_id in cmp_shipments.id.unique():
        shipment_df = cmp_shipments[cmp_shipments.id == shipment_id]
        device_ids = shipment_df.device_id.unique()
        print('shipment_id:',shipment_id)
        print('n devices:',len(device_ids))
        print('start:',shipment_df.start_date_time.values[0])
        print('stop:',shipment_df.end_date_time.values[0])
        for d_id in device_ids:
            print(d_id)
            curr_ts = test_ts[test_ts.device_id == d_id]
            curr_ts = curr_ts.set_index('date_time')

            fig, ax = plt.subplots(figsize=(8,4))
            curr_ts.temperature.plot()
            plt.axvline(x=shipment_df.start_date_time.values[0],
                        color='g')
            plt.axvline(x=shipment_df.end_date_time.values[0],
                        color='g')
            plt.show()

# COMMAND ----------

#subset on our good companies
good_cmp_names = ['Restaurant Depot','ULTCO','Niceland','Asian Pacific','Samherji hf.','Acme Smoked Fish']
good_shipments = tab_sh_df[tab_sh_df.company_name.isin(good_cmp_names)]
good_shipments = good_shipments[(good_shipments.start_date_time.notnull()) & (good_shipments.end_date_time.notnull())]
good_shipments = good_shipments[['company_name','id','start_date_time','end_date_time','length','device_id']]


# COMMAND ----------

#compute the average length of a shipment for a company
cmp_avg = good_shipments.groupby('company_name',as_index=False).agg({
    'length':lambda x:x.apply(lambda x:x.total_seconds()/(60*10)).mean()
})
cmp_avg.rename(columns={'length':'cmp_avg_length'},inplace=True)
good_shipments = pd.merge(good_shipments,cmp_avg,on='company_name')

# COMMAND ----------

#load the relevant time series
label_ts = spark.sql(f'''
    select 
        dtt.device_id,
        dtt.date_time,
        dtt.temperature
    from dev_silver.device_temp_time dtt
    where dtt.device_id in ({str(list(good_shipments.device_id.unique()))[1:-1]})
    and dtt.temperature is not null
''')
label_ts = label_ts.toPandas()

# COMMAND ----------

#subset on devices that actually have pretty complete time series data
merged = pd.merge(label_ts,good_shipments,on='device_id')
merged = merged[(merged.date_time >= merged.start_date_time) & (merged.date_time <= merged.end_date_time)]
merged['length'] = merged['length'].apply(lambda x:x.total_seconds()/(60*10))
agged = merged.groupby('device_id',as_index=False).agg({'date_time':'count','length':lambda x:x.values[0]})
good_device_id = agged[agged.date_time >= .9*agged.length].device_id.unique()

# COMMAND ----------

good_shipments = good_shipments[good_shipments.device_id.isin(good_device_id)]

# COMMAND ----------

good_shipments.reset_index(drop=True,inplace=True)

# COMMAND ----------

# MAGIC %md Some of our stop times are still clearly bad. We're going to go through and hand label 300 (don't bother with this bit if reviewing)

# COMMAND ----------

def plot_shipment(row):
    
    print(row)
    curr_ts = label_ts[label_ts.device_id == row.device_id]
    curr_ts = curr_ts[(curr_ts.date_time <= (row.start_date_time + pd.Timedelta(10*3*int(row.cmp_avg_length),'min')))]
    curr_ts = curr_ts.sort_values('date_time').set_index('date_time')

    fig, ax = plt.subplots(figsize=(8,4))
    curr_ts.temperature.plot()
    plt.axvline(x=row.start_date_time,
                color='g')
    plt.axvline(x=row.end_date_time,
                color='g')
    plt.show()

# COMMAND ----------

# MAGIC %md We used the plots below to go through our sample dataset.
# MAGIC 
# MAGIC If the current stop time was visible fine, it was labeled 'good' and not changed.
# MAGIC If it was after the end of the time series but appear that it should not be, it was labeled 'max' and given the last pointin the ts.
# MAGIC If it was obviously some other time, that time was entered.
# MAGIC If there was not time series, it was labeled 'false' and dropped from the dataset.

# COMMAND ----------

sampled = good_shipments.sample(300,random_state=42)
plot_shipment(sampled.iloc[299])

# COMMAND ----------

corrected_end_time_labels0 = [
    'good','2022-04-08 16:00:00','good','good','2022-05-04 10:20:27.120000','good','good','good','good','good',
    'good','good','good','good','good','good','2022-03-25 12:24:00','good','good','good',
    'good','2022-04-21 12:39:46.536000','2022-05-03 15:00:00','2022-04-05 11:30:00','good','good','2022-04-11 15:16:01.065000','2021-11-24 16:02:53.937000','2022-03-31 20:00:00','good',
    'good','good','good','good','good','good','good','false','good','2022-03-30 11:45:09',
    '2022-04-28 12:00:00','good','good','good','2022-01-29 20:00:51.353000','2022-02-14 01:44:14.371000','good','good','good','good',
    'good','2022-03-28 14:30:46','good','2022-05-10 10:30:37.360000','good','2022-03-25 10:00:00','good','good','2022-05-05 12:30:32.167000','2022-03-25 17:01:00',
    'good','good','2022-03-28 21:00:00','good','2021-11-01 10:44:12.036000','good','max','good','good','good',
    'good','good','good','max','good','2022-04-25 9:50:10','good','2021-05-31 22:30:31.335000','good','max',
    'good','good','good','good','good','2022-03-11 22:06:00','good','good','good','good',
    'max','good','good','good','max','max','good','good','good','good'
]
corrected_end_time_labels1 = [
    'good','good','good','good','good','good','good','good','good','good',
    'good','good','good','good','good','good','2022-04-26 12:34:14.419000','good','good','good',
    'good','good','good','good','good','good','good','good','good','max',
    'good','good','good','2022-05-06 16:47:00','good','good','good','good','good','good',
    'good','good','good','good','good','good','good','max','good','good',
    '2022-03-28 10:26:00','good','2022-04-01 12:37:42.941000','good','good','good','good','good','good','good',
    'good','good','good','good','good','max','good','2022-04-07 13:00:18','good','good',
    'good','good','good','good','2022-05-02 17:00:00','good','good','good','2022-04-11 12:00:00','good',
    'good','good','good','good','good','max','good','2022-05-18 11:30:08.718000','good','good',
    '2022-05-09 20:00:00','good','2022-01-24 04:00:03.117000','good','good','good','max','good','max','good'
]
corrected_end_time_labels2 = [
    'good','2022-03-28 11:00:00','good','good','good','good','good','false','good','good',
    'good','good','good','good','2022-03-29 10:36:00','good','2022-03-29 13:11:00','good','good','good',
    'good','2022-04-18 018:00:07.637000','good','good','2022-04-22 14:00:37','good','good','good','max','good',
    '2022-03-29 22:02:06','good','good','good','good','good','good','good','good','good',
    'max','good','false','2022-04-16 00:00:13.680000','good','good','2022-03-28 15:30:27','good','good','good',
    'good','good','false','good','false','good','false','good','good','2022-04-25 12:54:26.573000',
    'good','good','good','good','good','max','good','max','2022-04-07 14:34:13.596000','2022-05-11 11:27:23.656000',
    '2022-04-27 13:25:29.157000','good','good','good','2021-05-05 10:10:05.804000','good','good','good','good','good',
    'good','good','good','2022-04-04 17:00:41','good','good','good','2021-12-10 12:05:36.092000','good','good',
    'good','false','good','good','good','good','good','good','good','good'
]

# COMMAND ----------

corrected_end_time_labels = corrected_end_time_labels0+corrected_end_time_labels1+corrected_end_time_labels2

# COMMAND ----------

#relabel with our corrected times and subset
corrected_end_times = []
for n,label in enumerate(corrected_end_time_labels):
    if label == 'good':
        corrected_end_times.append(sampled.iloc[n].end_date_time)
    elif label == 'max':
        curr_ts = label_ts[label_ts.device_id == sampled.iloc[n].device_id]
        curr_ts = curr_ts[(curr_ts.date_time <= (sampled.iloc[n].start_date_time + pd.Timedelta(10*3*int(sampled.iloc[n].cmp_avg_length),'min')))]
        curr_ts = curr_ts.sort_values('date_time')
        corrected_end_times.append(curr_ts.date_time.values[-1])
    elif label == 'false':
        corrected_end_times.append('false')
    else:
        corrected_end_times.append(pd.to_datetime(label,yearfirst=True))
        
sampled['corrected_end_date_time'] = corrected_end_times

# COMMAND ----------

sampled = sampled[sampled.corrected_end_date_time != 'false']

# COMMAND ----------

# don't run so as not to overwrite
# sampled.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/non-gh/labeled_sample_shipments.p')

# COMMAND ----------

# MAGIC %md also going to examine some shipments that Brian and Sam hand labeled, but it looks like there's some errors there as well

# COMMAND ----------

hand_curated_shipments = spark.sql('''
    with non_gh_c_ids as (
    select c.id,c.name
        from dev_silver.company c
        where c.id not in (
            select ghc.id from dev_silver.company_gh ghc
        )
        order by c.name desc
    )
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
        s.stopped_by_gateway
    from dev_silver.shipment s
    right join non_gh_c_ids on non_gh_c_ids.id = s.company_id
    left join dev_silver.shipment_history shh on s.id = shh.shipment_id 
    where s.auto_generated = true 
    and s.stopped_by_gateway = false
    and (shh.user_id = '5761ec18-cbbf-11ec-873d-1f5433cba20e' or shh.user_id = 'd740d1e6-282e-11eb-b5d1-efa9199ac114')
''')
hand_curated_shipments = hand_curated_shipments.toPandas()

# COMMAND ----------

hand_curated_shipments = hand_curated_shipments.drop_duplicates()
hand_curated_shipments = pd.merge(hand_curated_shipments,device_mapping,left_on='id',right_on='shipment_id')


# COMMAND ----------

hand_curated_shipments['length'] = hand_curated_shipments.end_date_time - hand_curated_shipments.start_date_time
hand_curated_shipments = hand_curated_shipments[(hand_curated_shipments.start_date_time.notnull()) & (hand_curated_shipments.end_date_time.notnull())]
hand_curated_shipments = hand_curated_shipments[['company_name','id','start_date_time','end_date_time','length','device_id']]

# COMMAND ----------

hand_curated_shipments.company_name.value_counts()

# COMMAND ----------

hand_curated_ts = spark.sql(f'''
    select 
        dtt.device_id,
        dtt.date_time,
        dtt.temperature
    from dev_silver.device_temp_time dtt
    where dtt.device_id in ({str(list(hand_curated_shipments.device_id.unique()))[1:-1]})
    and dtt.temperature is not null
''')
hand_curated_ts = hand_curated_ts.toPandas()

# COMMAND ----------

# MAGIC %md We wanted to get a sense of the lift of this over non-gateway stopped shipment, so we set a naive baseline of setting the stop time to the end of the time series

# COMMAND ----------

naive_end_times = []
for _,row in hand_curated_shipments.iterrows():
    sub_ts = hand_curated_ts[hand_curated_ts.device_id == row.device_id].sort_values('date_time')
    if len(sub_ts) > 0:
        naive_end_times.append(sub_ts.date_time.values[-1])
    else:
        naive_end_times.append(None)

# COMMAND ----------

hand_curated_shipments['naive_end_time'] = naive_end_times
hand_curated_shipments = hand_curated_shipments[hand_curated_shipments.naive_end_time != None]

# COMMAND ----------

hand_curated_shipments['naive_miss_hours'] = (hand_curated_shipments.end_date_time - hand_curated_shipments.naive_end_time).apply(lambda x:x.total_seconds()/(60*10*6))

# COMMAND ----------

hand_curated_shipments['length'] = hand_curated_shipments.end_date_time - hand_curated_shipments.start_date_time

# COMMAND ----------

print(hand_curated_shipments.shape)

# COMMAND ----------

print(hand_curated_shipments[hand_curated_shipments.naive_miss_hours.apply(lambda x:np.abs(x)) <= hand_curated_shipments.length.apply(lambda x:np.sqrt(x.total_seconds()/(60*10*6)))].shape)

print(hand_curated_shipments[hand_curated_shipments.naive_miss_hours.apply(lambda x:np.abs(x)) <= 4].shape)

# COMMAND ----------

hc_cmp_avg = hand_curated_shipments.groupby('company_name',as_index=False).agg({
    'length':lambda x:x.apply(lambda x:x.total_seconds()/(60*10)).mean()
})
hc_cmp_avg.rename(columns={'length':'cmp_avg_length'},inplace=True)
hand_curated_shipments = pd.merge(hand_curated_shipments,hc_cmp_avg,on='company_name')

# COMMAND ----------

hc_merged = pd.merge(hand_curated_ts,hand_curated_shipments,on='device_id')
hc_merged = hc_merged[(hc_merged.date_time >= hc_merged.start_date_time) & (hc_merged.date_time <= hc_merged.end_date_time)]
hc_merged['length'] = hc_merged['length'].apply(lambda x:x.total_seconds()/(60*10))
hc_agged = hc_merged.groupby('device_id',as_index=False).agg({'date_time':'count','length':lambda x:x.values[0]})
hc_good_device_id = hc_agged[hc_agged.date_time >= .9*hc_agged.length].device_id.unique()
trimmed_hand_curated_shipments = hand_curated_shipments[hand_curated_shipments.device_id.isin(hc_good_device_id)]

# COMMAND ----------

# hand_curated_shipments.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/non-gh/be_sz_labeled_shipments.p')

# COMMAND ----------


