# Databricks notebook source
import pandas as pd
import numpy as np

# COMMAND ----------

brk_cnts = spark.sql('''
    select 
        d.device_id,
        dc.container_id,
        cnt.name,
        cnt.properties,
        cnt.group_id,
        cnt.company_id
    from container cnt
    join device_container dc on dc.container_id = cnt.id
    join device d on d.id = dc.device_id
    where cnt.company_id = '94081000-cd52-11eb-bec5-7fbfe2b8e643'
''')
brk_cnts = brk_cnts.toPandas()

# COMMAND ----------

brk_cnts = brk_cnts[brk_cnts.properties.str.match('.*model.*') | brk_cnts.name.str.match('.*olair.*')]

# COMMAND ----------

brk_cnts = brk_cnts[~brk_cnts.name.str.match('.*ongé.*')].reset_index(drop=True)

# COMMAND ----------

brk_cnts['power'] = 'solar direct drive'
brk_cnts['broad_type'] = 'icelined'

# COMMAND ----------

bur_cnts = spark.sql('''
    select 
        d.device_id,
        dc.container_id,
        cnt.name,
        cnt.properties,
        cnt.group_id,
        cnt.company_id
    from container cnt
    join device_container dc on dc.container_id = cnt.id
    join device d on d.id = dc.device_id
    where cnt.company_id = 'a649faf0-fb77-11eb-acd5-0f878c39c5a8'
''')
bur_cnts = bur_cnts.toPandas()

# COMMAND ----------

bur_cnts = bur_cnts[bur_cnts.properties.str.match('.*model.*') & bur_cnts.properties.str.match('.*frig.*')]

# COMMAND ----------

bur_cnts['make'] = bur_cnts.properties.apply(lambda x:x.split('"make":')[1].split(',')[0].replace('"',''))

# COMMAND ----------

bur_cnts['model'] = bur_cnts.properties.apply(lambda x:x.split('"model":')[1].split(',')[0].replace('"','').replace('}',''))

# COMMAND ----------

bur_cnts['power'] = np.where(
    (bur_cnts.model.str.match('.*SDD.*')) | (bur_cnts.model == ' null') | (bur_cnts.model == 'HTC-60'),
    'solar direct drive', 'electric'
)

bur_cnts['broad_type'] = 'icelined'

# COMMAND ----------

ug_cnts = spark.sql('''
    select 
        d.device_id,
        dc.container_id,
        cnt.name,
        cnt.properties,
        cnt.group_id,
        cnt.company_id
    from container cnt
    join device_container dc on dc.container_id = cnt.id
    join device d on d.id = dc.device_id
    where cnt.company_id = '819a5bb0-b47a-11e8-bed9-a7787a7e5890'
''')
ug_cnts = ug_cnts.toPandas()

# COMMAND ----------

ug_cnts = ug_cnts[ug_cnts.properties.str.match('.*frig.*')]

# COMMAND ----------

ug_cnts = ug_cnts[ug_cnts.properties.str.match('.*model.*')]

# COMMAND ----------

ug_cnts['make'] = ug_cnts.properties.apply(lambda x:x.split('"make":')[1].split(',')[0].replace('"','').strip())
ug_cnts['model'] = ug_cnts.properties.apply(lambda x:x.split('"model":')[1].split(',')[0].replace('"','').replace('}','').strip())

# COMMAND ----------

ug_cnts = ug_cnts[(~ug_cnts.model.str.match('.*GR151SF.*')) & (~ug_cnts.model.str.match('.*MF 314.*'))]

# COMMAND ----------

ug_cnts[['make','model']].value_counts()

# COMMAND ----------

ug_cnts['power'] = np.where(ug_cnts.model.isin(['VLS 054','VC-65F','VLS','ZLF 30DC SDD']),
                           'solar direct drive','electric')
ug_cnts['power'] = np.where(ug_cnts.model.isin(['RCW42EG']),
                           'electric/gas',ug_cnts['power'])
ug_cnts['broad_type'] = np.where(ug_cnts.model.isin(['RCW42EG','VC-65F']),
                                 'non_icelined','icelined')

# COMMAND ----------

ug_cnts[['power','broad_type']].value_counts()

# COMMAND ----------

sen_cnts = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/fridge_meta.p')

# COMMAND ----------

sen_cnts.columns

# COMMAND ----------

bur_cnts = bur_cnts.drop(columns=['make','model'])

# COMMAND ----------

non_sen_cnts = pd.concat([bur_cnts,ug_cnts,brk_cnts])

# COMMAND ----------

non_sen_cnts[['power','broad_type']].value_counts()

# COMMAND ----------

non_sen_d_ids = non_sen_cnts.device_id.values

# COMMAND ----------

sql_filter  = ','.join(["'" +i + "'" for i in non_sen_d_ids])
non_sen_ts = spark.sql('''
    select 
        dt.device_id,
        dt.temperature,
        dt.date_time
    from device_temp_time_silver dt 
    where dt.temperature is not null
    and dt.device_id in ({})
'''.format(sql_filter))
non_sen_ts = non_sen_ts.toPandas()

# COMMAND ----------

non_sen_ts[non_sen_ts.device_id == '420a84ea'].sort_values('date_time',ascending=False).iloc[:12096]

# COMMAND ----------

sen_ts = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/twelve_week_split_ts.p')
sen_cnts = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/fridge_meta.p')

# COMMAND ----------

sen_ts

# COMMAND ----------

sen_master_ts = pd.DataFrame()
for n,cnt_id in enumerate(sen_ts.cnt_id.unique()):
    if n%10 == 0:
        print(n)
    sub_ts = sen_ts[sen_ts.cnt_id == cnt_id].sort_values(by='time',ascending=False)
    sub_ts = sub_ts.iloc[:12096].reset_index(drop=True)
    master_ts = pd.concat([master_ts,sub_ts])

# COMMAND ----------

sen_good_ids = sen_master_ts.series_id.value_counts()[sen_master_ts.series_id.value_counts() == 12096].index
sen_master_ts = sen_master_ts[sen_master_ts.series_id.isin(sen_good_ids)]

# COMMAND ----------

sen_master_ts_alarms = pd.DataFrame()
for cnt_id in sen_master_ts.cnt_id.unique():
    frame = sen_master_ts[sen_master_ts.cnt_id == cnt_id]
    
    frame['hot'] = np.where(frame.temperature >= 8, 1, 0)
    frame['cold'] = np.where(frame.temperature <= -0.5, 1, 0)

    frame['hot_alarm'] = frame.hot.rolling(window=60).mean()
    frame['hot_alarm'] = np.where(frame['hot_alarm'] == 1, 1, 0)

    frame['cold_alarm'] = frame.cold.rolling(window=6).mean()
    frame['cold_alarm'] = np.where(frame['cold_alarm'] == 1, 1, 0)
    
    sen_master_ts_alarms = pd.concat([sen_master_ts_alarms,frame])

# COMMAND ----------

sen_master_ts_alarms = sen_master_ts_alarms[['cnt_id','time','temperature','hot_alarm','cold_alarm']]

# COMMAND ----------

sen_alarm_dict = defaultdict()
for cnt_id in sen_master_ts_alarms.cnt_id.unique():
    sen_alarm_dict[cnt_id] = defaultdict()
    sub_df = sen_master_ts_alarms[sen_master_ts_alarms.cnt_id == cnt_id]
    for col in ['hot_alarm','cold_alarm']:
        n_change_ix = np.where(sub_df[col].shift() != sub_df[col],1,0).sum()
        if sub_df[col].values[0] == 0:
            sen_alarm_dict[cnt_id][f'n_{col}'] = (n_change_ix+1)//2
        elif sub_df[col].values[0] == 1:
            sen_alarm_dict[cnt_id][f'n_{col}'] = (n_change_ix+2)//2
# sen_alarm_dict = get_alarm_changes(sen_master_ts_alarms)
sen_alarm_df = pd.DataFrame.from_dict(sen_alarm_dict,orient='index').reset_index().rename(columns={'index':'device_id'})
sen_alarm_df['hot_alarms_week'] = sen_alarm_df['n_hot_alarm']/12
sen_alarm_df['cold_alarms_week'] = sen_alarm_df['n_cold_alarm']/12

# COMMAND ----------

sen_master_ts_alarms = sen_master_ts_alarms.rename(columns={'cnt_id':'device_id'})

# COMMAND ----------

non_sen_master_ts_alarms

# COMMAND ----------

non_sen_master_ts = pd.DataFrame()
for n,d_id in enumerate(non_sen_ts.device_id.unique()):
    if n%10 == 0:
        print(n)
    sub_ts = non_sen_ts[non_sen_ts.device_id == d_id].sort_values(by='date_time',ascending=False)
    sub_ts = sub_ts.iloc[:12096].reset_index(drop=True)
    non_sen_master_ts = pd.concat([non_sen_master_ts,sub_ts])

# COMMAND ----------

val_counts = non_sen_master_ts.device_id.value_counts()[non_sen_master_ts.device_id.value_counts() == 12096]
non_sen_master_ts = non_sen_master_ts[non_sen_master_ts.device_id.isin(val_counts.index)]

# COMMAND ----------

non_sen_master_ts_alarms = pd.DataFrame()
for device_id in non_sen_master_ts.device_id.unique():
    frame = non_sen_master_ts[non_sen_master_ts.device_id == device_id]
    
    frame['hot'] = np.where(frame.temperature >= 8, 1, 0)
    frame['cold'] = np.where(frame.temperature <= -0.5, 1, 0)

    frame['hot_alarm'] = frame.hot.rolling(window=60).mean()
    frame['hot_alarm'] = np.where(frame['hot_alarm'] == 1, 1, 0)

    frame['cold_alarm'] = frame.cold.rolling(window=6).mean()
    frame['cold_alarm'] = np.where(frame['cold_alarm'] == 1, 1, 0)
    
    non_sen_master_ts_alarms = pd.concat([non_sen_master_ts_alarms,frame])

# COMMAND ----------

from collections import defaultdict
def get_alarm_changes(alarm_ts_df):
    alarm_dict = defaultdict()
    for device_id in alarm_ts_df.device_id.unique():
        alarm_dict[device_id] = defaultdict()
        sub_df = alarm_ts_df[alarm_ts_df.device_id == device_id]
        for col in ['hot_alarm','cold_alarm']:
            n_change_ix = np.where(sub_df[col].shift() != sub_df[col],1,0).sum()
            if sub_df[col].values[0] == 0:
                alarm_dict[device_id][f'n_{col}'] = (n_change_ix+1)//2
            elif sub_df[col].values[0] == 1:
                alarm_dict[device_id][f'n_{col}'] = (n_change_ix+2)//2
    
    return alarm_dict
            
non_sen_alarm_dict = get_alarm_changes(non_sen_master_ts_alarms)

# COMMAND ----------

non_sen_alarm_df = pd.DataFrame.from_dict(non_sen_alarm_dict,orient='index').reset_index().rename(columns={'index':'device_id'})
non_sen_alarm_df['hot_alarms_week'] = non_sen_alarm_df['n_hot_alarm']/12
non_sen_alarm_df['cold_alarms_week'] = non_sen_alarm_df['n_cold_alarm']/12

# COMMAND ----------

pd.merge(non_sen_alarm_df,non_sen_cnts[['device_id','power','broad_type','make','model']],on='device_id',how='inner')

# COMMAND ----------

non_sen_ts_agged = non_sen_master_ts.groupby('device_id',as_index=False).agg({
    'temperature':[
        lambda x:(x.quantile(.9)-x.quantile(.1)),
        lambda x:(len(x[(x<=8) & (x>=2)])/len(x))
    ]
})

# COMMAND ----------

non_sen_ts_agged = pd.merge(non_sen_ts_agged,non_sen_cnts[['device_id','power','broad_type','make','model']],on='device_id',how='inner')
non_sen_ts_agged.columns = ['device_id','(device_id, )','volatility','time_in_range','power','broad_type','make','model']
non_sen_ts_agged = non_sen_ts_agged[['device_id','volatility','time_in_range','power','broad_type','make','model']]

# COMMAND ----------

non_sen_ts_agged[['power','broad_type']].value_counts()

# COMMAND ----------

sen_ts_agged = sen_master_ts.groupby('cnt_id',as_index=False).agg({
    'temperature':[
        lambda x:(x.quantile(.9)-x.quantile(.1)),
        lambda x:(len(x[(x<=8) & (x>=2)])/len(x))
    ]
})
sen_ts_agged = pd.merge(sen_ts_agged,sen_cnts[['id','power','broad_type','make','model']],left_on='cnt_id',right_on='id',how='inner')
sen_ts_agged.columns = ['device_id','volatility','time_in_range','cnt_id1','power','broad_type','make','model']
sen_ts_agged = sen_ts_agged[['device_id','volatility','time_in_range','power','broad_type','make','model']]
sen_ts_agged

# COMMAND ----------

sen_ts_agged[['power','broad_type']].value_counts()

# COMMAND ----------

sen_alarm_df = pd.merge(sen_alarm_df,sen_cnts[['id','power','broad_type','make','model']],left_on='device_id',right_on='id',how='inner')
sen_alarm_df.columns = ['device_id','n_hot_alarm','n_cold_alarm','hot_alarms_week','cold_alarms_week','id','power','broad_type','make','model']
sen_alarm_df = sen_alarm_df[['device_id','n_hot_alarm','n_cold_alarm','hot_alarms_week','cold_alarms_week','power','broad_type','make','model']]
sen_alarm_df

# COMMAND ----------

non_sen_alarm_df = pd.merge(non_sen_alarm_df,non_sen_cnts[['device_id','power','broad_type','make','model']],on='device_id',how='inner')
non_sen_alarm_df

# COMMAND ----------

all_ts_agged = pd.concat([sen_ts_agged,non_sen_ts_agged])
all_alarm_df = pd.concat([sen_alarm_df,non_sen_alarm_df])

# COMMAND ----------

power_ts_agged = all_ts_agged.groupby('power',as_index=False).agg({'volatility':'mean','time_in_range':'mean','device_id':'count'})
power_ts_agged

# COMMAND ----------

ins_ts_agged = all_ts_agged.groupby('broad_type',as_index=False).agg({'volatility':'mean','time_in_range':'mean','device_id':'count'})
ins_ts_agged

# COMMAND ----------

power_alarm_agged = all_alarm_df.groupby('power',as_index=False).agg({'hot_alarms_week':'mean','cold_alarms_week':'mean','device_id':'count'})
power_alarm_agged

# COMMAND ----------

ins_alarm_agged = all_alarm_df.groupby('broad_type',as_index=False).agg({'hot_alarms_week':'mean','cold_alarms_week':'mean','device_id':'count'})
ins_alarm_agged

# COMMAND ----------

ins_all = pd.merge(ins_ts_agged,ins_alarm_agged,on='broad_type')
ins_all.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/ins_scorecard_v0.p')

# COMMAND ----------

power_all = pd.merge(power_ts_agged,power_alarm_agged,on='power')
power_all.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/power_scorecard_v0.p')

# COMMAND ----------

ins_all = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/ins_scorecard_v0.p')
power_all = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/power_scorecard_v0.p')

# COMMAND ----------

ins_all

# COMMAND ----------

power_all

# COMMAND ----------

power_all[['volatility','time_in_range','hot_alarms_week','cold_alarms_week']].corr()

# COMMAND ----------


