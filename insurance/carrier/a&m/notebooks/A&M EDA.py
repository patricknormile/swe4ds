# Databricks notebook source
# MAGIC %pip install geopandas

# COMMAND ----------

#note: if running with the entire ts, run on single-node-large cluster. else, can run on smaller cluster

import pandas as pd
import numpy as np 
import os
from collections import defaultdict
import geopandas as gpd
from shapely.geometry import Point
from pyspark.sql import SQLContext
import matplotlib.pyplot as plt
import seaborn as sns
sns.set()
import warnings
warnings.filterwarnings("ignore")

pd.set_option('display.max_columns', None)

#controls for re-creating vs loading previously computed dataframes
recreate_ts = False
recreate_mapping = True
recreate_master = False
recreate_agged = False

# COMMAND ----------

#load in data
sqlContext = SQLContext(sc)
sqlContext


# COMMAND ----------

# MAGIC %md # Funtion for time series
# MAGIC 
# MAGIC Split alarm column into various alarms

# COMMAND ----------

def split_alarms(df):
    '''
    Splits alarm strings into component parts
    Returns df with cols for component parts of all alarms
    
    kwargs:
        df -- dataframe; df of carrier ts data to read in
    '''
    max_num_alarms = 1 + df.apply(lambda x: x.AlarmCodes.count(';'), axis=1).max()
    print(max_num_alarms)
    alarm_cols = ['Alarm' + str(i) for i in range(max_num_alarms)]
    
    def _split_alarms(row):
        split_row = row.AlarmCodes.split(';')
        num_to_pad = max_num_alarms - len(split_row)
        padded_alarms = np.pad(split_row, pad_width=(0, num_to_pad))
        return padded_alarms

    df[alarm_cols] = df.apply(lambda row:\
                            _split_alarms(row), axis=1, result_type='expand')
    
    print('split alarms!')
    
    alarm_cols = ['AlarmNumber', 'AlarmCode', 'AlarmActive', 'AlarmChangedTime']
    for idx in range(max_num_alarms):
        print(idx)
        curr_col = 'Alarm{}'.format(idx)
        df.loc[(df[curr_col]=='0'), curr_col] = 'np.nan|np.nan|np.nan|np.nan'
        curr_alarm_cols = [col+str(idx) for col in alarm_cols]
        df[curr_alarm_cols] = df.apply(lambda row:\
                    row[curr_col].split('|'), axis=1, result_type='expand')
    return df 

# COMMAND ----------

# MAGIC %md # Load time series & Mapping

# COMMAND ----------

if recreate_ts : 
    #load in raw ts data
    spark_ts = sqlContext.sql(
        '''
        select *
        from tp_carrier_bronze.amcstl_2021_20220110
        '''
    )
    ts = spark_ts.toPandas()

    ###SPLIT OUT ALARMS###

    #subset on non-null alarm rows
    ts_nonnull = ts[ts.AlarmCodes.notnull()]
    ts_nonnull_split = split_alarms(ts_nonnull)

    #filter down to just alarm cols
    cols = ['ReadID','AlarmNumber0','AlarmCode0','AlarmActive0','AlarmChangedTime0',
            'AlarmNumber1','AlarmCode1','AlarmActive1','AlarmChangedTime1',
            'AlarmNumber2','AlarmCode2','AlarmActive2','AlarmChangedTime2',
            'AlarmNumber3','AlarmCode3','AlarmActive3','AlarmChangedTime3',
            'AlarmNumber4','AlarmCode4','AlarmActive4','AlarmChangedTime4',
            'AlarmNumber5','AlarmCode5','AlarmActive5','AlarmChangedTime5',
            'AlarmNumber6','AlarmCode6','AlarmActive6','AlarmChangedTime6',
            'AlarmNumber7','AlarmCode7','AlarmActive7','AlarmChangedTime7']
    merge_alarms = ts_nonnull_split[cols]

    #then merge back onto entire ts to get expanded alarm cols
    ts = pd.merge(ts,merge_alarms,left_on='ReadID',right_on='ReadID',how='left')

    ts['EventDateTimeUTC'] = pd.to_datetime(ts['EventDateTimeUTC'],yearfirst=True)
    ts = ts.replace({'np.nan':np.nan})    
    
    #save
    ts.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_split_alarm_ts.p')

else : 
    ts = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_split_alarm_ts.p')

ts_rows, ts_cols = ts.shape    
print(f"Time series data loaded with {ts_rows} rows and {ts_cols} columns")

# COMMAND ----------

if recreate_mapping :
    #load in fleed mapping
    spark_mapping = sqlContext.sql(
        '''
        select *
        from tp_carrier_bronze.amcstl_fleet_to_asset_data_20220110
        '''
    )
    mapping = spark_mapping.toPandas()
    #save
    
else : 
    #load
    pass


# COMMAND ----------

# MAGIC %md # Split assets DF

# COMMAND ----------

def split_asset_df(asset,asset_df,max_gap,min_shipment_length):
    '''
    Takes in ts df of one asseet and splits it into logical shipments
    Returns df with only readings in shipments and a col for shipment ids
    kwargs:
    asset -- str; asset name
    asset_df -- dataframe; asset time series df
    max_gap -- str in format 'D days HH:MM:SS'; maximum gap allowable between readings in a shipment
    min_shipment_length -- str in format 'D days HH:MM:SS'; minimum allowed length of a shipment
    '''
    split_df = pd.DataFrame()
    
    #remove all readings w/o temperature
    asset_df = asset_df[asset_df.SetpointTemp1.notnull()]
    asset_df.reset_index(drop=True,inplace=True)
    #create additional ts df of just regularly scheduled readings (we'll use asset_ts_df to divide it into segments,
    #then loop back and include non-regularly scheduled readings (eg alarm-triggered readings) in our final segments)
    asset_ts_df = asset_df[(asset_df.EventType.isin(['SingleTempCarrier(Schedule)','MultiTempCarrier(Schedule)']))]
    
    asset_ts_df.drop_duplicates(subset=['EventDateTimeUTC','EventType'],inplace=True)

    if len(asset_ts_df) > 0:
        #compute time diff between readings
        asset_ts_df['lag'] = asset_ts_df.EventDateTimeUTC - asset_ts_df.EventDateTimeUTC.shift(1)
        #record where setpoint temp, control mode, or event type changes or there was a big enough gap between readings
        change_ix = list(asset_ts_df[(asset_ts_df.lag > max_gap) | 
                                    (asset_ts_df.SetpointTemp1.shift() != asset_ts_df.SetpointTemp1) | 
                                    (asset_ts_df.ControlMode.shift() != asset_ts_df.ControlMode) | 
                                    (asset_ts_df.EventType.shift() != asset_ts_df.EventType)].index)
        #add last index value if it's not already a change idx
        if change_ix[-1] != asset_ts_df.index[-1]:
            change_ix.append(asset_ts_df.index.values[-1])
        #counters for segment ids
        ship_counter = 0
        stor_counter = 0
        uk_counter = 0
        #iterate through segments
        for n in range(1,len(change_ix) - 1):
            #some slicing shenanigans 
            if n == 1:
                curr_seg = asset_ts_df.loc[0:change_ix[n]-1]
                curr_seg_plus = asset_df.loc[0:change_ix[n]-1]
            else:
                curr_seg = asset_ts_df.loc[change_ix[n]:change_ix[n+1]-1]
                curr_seg_plus = asset_df.loc[change_ix[n]:change_ix[n+1]-1]
            #say it's a shipment if it moves enough in there and is long enough
            if (((curr_seg.EventDateTimeUTC.max() - curr_seg.EventDateTimeUTC.min()) 
                    > pd.Timedelta(min_shipment_length)) & 
                (curr_seg.distance_from_previous.mean() > 500)):
                curr_seg_plus['seg_id'] = curr_seg_plus.AssetName.values[0] + '_sh' + str(ship_counter)
                curr_seg_plus['seg_type'] = 'sh'
                ship_counter += 1
            
            #say it's storage if it doesn't fit the shipment criteria and doesn't really move
            elif (curr_seg.distance_from_previous.mean() < 500):
                curr_seg_plus['seg_id'] = curr_seg_plus.AssetName.values[0] + '_st' + str(stor_counter)
                curr_seg_plus['seg_type'] = 'st'
                stor_counter += 1
            
            #else label as unknown (end up with only ~15k unknown rows out of 8mil, we can exclude them)
            else:
                curr_seg_plus['seg_id'] = curr_seg_plus.AssetName.values[0] + '_uk' + str(uk_counter)
                curr_seg_plus['seg_type'] = 'uk'
                uk_counter += 1
            
            split_df = pd.concat([split_df,curr_seg_plus])
    else:
        print(asset, 'has no good values')

    return split_df

def split_whole_df(df,max_gap,min_shipment_length):
    '''
    Takes in ts df of one multiple assets and splits it into logical shipments
    Returns df with only readings in shipments and a col for shipment ids
    kwargs:
    df -- dataframe; dataframe of multiple asset time series
    max_gap -- str in format 'D days HH:MM:SS'; maximum gap allowable between readings in a shipment
    min_shipment_length -- str in format 'D days HH:MM:SS'; minimum allowed length of a shipment
    '''
    master = pd.DataFrame()
    for i,asset in enumerate(df.AssetName.unique()):
        if i%20 == 0:
            print(i)
        asset_df = df[df.AssetName == asset]
        shipment_asset_df = split_asset_df(asset = asset
                                      , asset_df = asset_df
                                      , max_gap = max_gap
                                      , min_shipment_length = min_shipment_length)
        master = pd.concat([master,shipment_asset_df])
    return master

# COMMAND ----------

if recreate_master : 
    #first, clean the ts and add distance data (warning, this takes many hours)
    master = pd.DataFrame()
    for n,asset_name in enumerate(ts.AssetName.unique()):
        if n%20==0:
            print(n)
        #get ts for one asset
        sub = ts[ts.AssetName == asset_name]
        #remove weird case where reefer resets
        sub = sub[(sub.Latitude != 0)]
        sub = sub.sort_values('EventDateTimeUTC').reset_index(drop=True)
        #get point to point distances
        gdf = gpd.GeoDataFrame(geometry=gpd.points_from_xy(sub.Longitude, sub.Latitude),
                               crs="EPSG:4326").to_crs("EPSG:2163")
        sub['distance_from_previous'] = gdf.distance(gdf.shift(1))

        master = pd.concat([master,sub])
        
    #save it
    master.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_split_alarm_ts_distance.p')
    
    #now split all the time series (again, takes about 3 hours)
    master_split = split_whole_df(master,max_gap = '0 days 12:05:00', min_shipment_length = '0 days 2:05:00')
    
    #save it
    master_split.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_sh_st_split.p')
    
else : 
    #master = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_split_alarm_ts_distance.p')
    master_split = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_sh_st_split.p')
    
ms_rows, ms_cols = master_split.shape
print(f"Master split data frame loaded with {ms_rows} rows and {ms_cols} columns")

# COMMAND ----------

###ADDITIONAL PREP/CLEANING###

#convert to numeric, were objects for some reason
for col in ['AlarmCode0','AlarmCode1','AlarmCode2','AlarmCode3','AlarmCode4','AlarmCode5','AlarmCode6','AlarmCode7']:
    master_split[col] = pd.to_numeric(master_split[col])

#occasionnally get 'reset' readings, which (0,0) lat long reading, exclude those
master_split = master_split[master_split.Latitude > 10]


# COMMAND ----------

#split into shipment and storage dfs
shipment_ts = master_split[master_split.seg_type == 'sh']
storage_ts = master_split[master_split.seg_type == 'st']


# COMMAND ----------

master_split.head()

# COMMAND ----------

# MAGIC %md # Aggregated data frame

# COMMAND ----------

model_df = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/model_info.p')
if recreate_agged : 
    #aggregate into individual shipments/storage sessions with summary info
    ship_agged = shipment_ts.groupby('seg_id',as_index=False).agg({
        'EventDateTimeUTC':[lambda x:x.values[0],lambda x:x.values[-1]],
        'TRUModelNumber':lambda x:x.values[0],
        'AssetName':lambda x:x.values[0],
        'ControlMode':lambda x:x.values[0],
        'SwitchOnHours':'mean',
        'EngineRunHours':'mean',
        'StandbyHours':'mean',
        'SetpointTemp1':lambda x:x.values[0],
        'AmbientTemp':['mean','min','max'],
        'ReturnAirTemp1':['mean','min','max'],
        'SupplyAirTemp1':['mean','min','max'],
        'FuelLevel':['mean','min','max'],
        'Latitude':[lambda x:x.values[0],lambda x:x.values[-1]],
        'Longitude':[lambda x:x.values[0],lambda x:x.values[-1]],
        'AlarmCode0':'max','AlarmCode1':'max','AlarmCode2':'max','AlarmCode3':'max',
        'AlarmCode4':'max','AlarmCode5':'max','AlarmCode6':'max','AlarmCode7':'max'
    })

    stor_agged = storage_ts.groupby('seg_id',as_index=False).agg({
        'EventDateTimeUTC':[lambda x:x.values[0],lambda x:x.values[-1]],
        'TRUModelNumber':lambda x:x.values[0],
        'AssetName':lambda x:x.values[0],
        'ControlMode':lambda x:x.values[0],
        'SwitchOnHours':'mean',
        'EngineRunHours':'mean',
        'StandbyHours':'mean',
        'SetpointTemp1':lambda x:x.values[0],
        'AmbientTemp':['mean','min','max'],
        'ReturnAirTemp1':['mean','min','max'],
        'SupplyAirTemp1':['mean','min','max'],
        'FuelLevel':['mean','min','max'],
        'Latitude':[lambda x:x.values[0],lambda x:x.values[-1]],
        'Longitude':[lambda x:x.values[0],lambda x:x.values[-1]],
        'AlarmCode0':'max','AlarmCode1':'max','AlarmCode2':'max','AlarmCode3':'max',
        'AlarmCode4':'max','AlarmCode5':'max','AlarmCode6':'max','AlarmCode7':'max'
    })
    #rename our cols
    ship_agged = ship_agged.droplevel(axis=1, level=0)
    ship_agged.columns = ['ship_id','start','stop','TRUModelNumber','AssetName','ControlMode',
                          'SwitchOnHours','EngineRunHours','StandbyHours',
                          'SetpointTemp1','AmbientTemp_mean','AmbientTemp_min','AmbientTemp_max',
                          'ReturnAirTemp1_mean','ReturnAirTemp1_min','ReturnAirTemp1_max','SupplyAirTemp1_mean','SupplyAirTemp1_min','SupplyAirTemp1_max',
                          'FuelLevel_mean','FuelLevel_min','FuelLevel_max',
                          'Latitude_start','Latitude_stop','Longitude_start','Longitude_stop',
                          'AlarmCode0','AlarmCode1','AlarmCode2','AlarmCode3','AlarmCode4','AlarmCode5','AlarmCode6','AlarmCode7']

    stor_agged = stor_agged.droplevel(axis=1, level=0)
    stor_agged.columns = ['ship_id','start','stop','TRUModelNumber','AssetName','ControlMode',
                          'SwitchOnHours','EngineRunHours','StandbyHours',
                          'SetpointTemp1','AmbientTemp_mean','AmbientTemp_min','AmbientTemp_max',
                          'ReturnAirTemp1_mean','ReturnAirTemp1_min','ReturnAirTemp1_max','SupplyAirTemp1_mean','SupplyAirTemp1_min','SupplyAirTemp1_max',
                          'FuelLevel_mean','FuelLevel_min','FuelLevel_max',
                          'Latitude_start','Latitude_stop','Longitude_start','Longitude_stop',
                          'AlarmCode0','AlarmCode1','AlarmCode2','AlarmCode3','AlarmCode4','AlarmCode5','AlarmCode6','AlarmCode7']
    #create flags for temp alarms
    ship_agged['temp_alarm_flag'] = np.where((ship_agged.AlarmCode0.isin([53,62,63])) | 
                                             (ship_agged.AlarmCode1.isin([53,62,63])) | 
                                             (ship_agged.AlarmCode2.isin([53,62,63])) | 
                                             (ship_agged.AlarmCode3.isin([53,62,63])) | 
                                             (ship_agged.AlarmCode4.isin([53,62,63])) | 
                                             (ship_agged.AlarmCode5.isin([53,62,63])) | 
                                             (ship_agged.AlarmCode6.isin([53,62,63])) | 
                                             (ship_agged.AlarmCode7.isin([53,62,63])),1,0)
    stor_agged['temp_alarm_flag'] = np.where((stor_agged.AlarmCode0.isin([53,62,63])) | 
                                             (stor_agged.AlarmCode1.isin([53,62,63])) | 
                                             (stor_agged.AlarmCode2.isin([53,62,63])) | 
                                             (stor_agged.AlarmCode3.isin([53,62,63])) | 
                                             (stor_agged.AlarmCode4.isin([53,62,63])) | 
                                             (stor_agged.AlarmCode5.isin([53,62,63])) | 
                                             (stor_agged.AlarmCode6.isin([53,62,63])) | 
                                             (stor_agged.AlarmCode7.isin([53,62,63])),1,0)

    mech_fail_alarms = [
        4,6,7,11,12,13,14,15,16,17,18,20,
        30,31,32,35,39,41,51,56,71,72,
        74,75,76,77,96,100,101,102,204,255,
        2003,2004,2005,2006,3000,3002,5005,
        5006,5008,5009,5010,5024,5025,5026,
        5027,5028,5030,5031,5032,5033,5034,
        6000,6002,21100,22100,22103,22400,
        22403,22500,22503,22800,22803,23100,
        23101,23800,23803,24100,24103,24200,
        24203,24300,24303,24400,24403,25100,
        25200,25300,25400,25500,25503,25600,
        25603,25800,25803,26100,26105,26106,
        26109,26110,26217,26218,26300,26500,
        27100,29000,29001,29002,29006
    ]

    #create flag for mechanical failure alarms
    ship_agged['mech_fail_flag'] = np.where((ship_agged.AlarmCode0.isin(mech_fail_alarms)) | 
                                             (ship_agged.AlarmCode1.isin(mech_fail_alarms)) | 
                                             (ship_agged.AlarmCode2.isin(mech_fail_alarms)) | 
                                             (ship_agged.AlarmCode3.isin(mech_fail_alarms)) | 
                                             (ship_agged.AlarmCode4.isin(mech_fail_alarms)) | 
                                             (ship_agged.AlarmCode5.isin(mech_fail_alarms)) | 
                                             (ship_agged.AlarmCode6.isin(mech_fail_alarms)) | 
                                             (ship_agged.AlarmCode7.isin(mech_fail_alarms)),1,0)
    stor_agged['mech_fail_flag'] = np.where((stor_agged.AlarmCode0.isin(mech_fail_alarms)) | 
                                             (stor_agged.AlarmCode1.isin(mech_fail_alarms)) | 
                                             (stor_agged.AlarmCode2.isin(mech_fail_alarms)) | 
                                             (stor_agged.AlarmCode3.isin(mech_fail_alarms)) | 
                                             (stor_agged.AlarmCode4.isin(mech_fail_alarms)) | 
                                             (stor_agged.AlarmCode5.isin(mech_fail_alarms)) | 
                                             (stor_agged.AlarmCode6.isin(mech_fail_alarms)) | 
                                             (stor_agged.AlarmCode7.isin(mech_fail_alarms)),1,0)    
    
    #create flags for temp alarms caused by mechanical failure and those not
    ship_agged['mech_temp_alarm_flag'] = np.where((ship_agged.mech_fail_flag == 1) & (ship_agged.temp_alarm_flag == 1),1,0)
    stor_agged['mech_temp_alarm_flag'] = np.where((stor_agged.mech_fail_flag == 1) & (stor_agged.temp_alarm_flag == 1),1,0)

    ship_agged['non_mech_temp_alarm_flag'] = np.where((ship_agged.mech_fail_flag == 0) & (ship_agged.temp_alarm_flag == 1),1,0)
    stor_agged['non_mech_temp_alarm_flag'] = np.where((stor_agged.mech_fail_flag == 0) & (stor_agged.temp_alarm_flag == 1),1,0)    
    
    #create shipment length measures
    ship_agged['length'] = pd.to_datetime(ship_agged.stop,yearfirst=True)-pd.to_datetime(ship_agged.start,yearfirst=True)
    stor_agged['length'] = pd.to_datetime(stor_agged.stop,yearfirst=True)-pd.to_datetime(stor_agged.start,yearfirst=True)
    
    #remove outliers/clearly non-sensically timed shipments
    ship_agged = ship_agged[(ship_agged.length < '14 days 0:0:0')]
    stor_agged = stor_agged[(stor_agged.length >= '0 days 2:0:0') & (stor_agged.length < '28 days 0:0:0')]
    
    #read in model data and add to agged dfs

    ship_agged = pd.merge(ship_agged,model_df.reset_index(),left_on='TRUModelNumber',right_on='index')
    stor_agged = pd.merge(stor_agged,model_df.reset_index(),left_on='TRUModelNumber',right_on='index')
    
    #save it
    ship_agged.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_ship_agged.p')
    stor_agged.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_stor_agged.p')

    
else : 
    #read it back in
    ship_agged = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_ship_agged.p')
    stor_agged = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_stor_agged.p')    

# COMMAND ----------

ship_agged

# COMMAND ----------

stor_agged

# COMMAND ----------

#divide into fresh and frozen
froz_ship_agged = ship_agged[ship_agged.SetpointTemp1 < 0]
fresh_ship_agged = ship_agged[ship_agged.SetpointTemp1 > 0]

froz_stor_agged = stor_agged[stor_agged.SetpointTemp1 < 0]
fresh_stor_agged = stor_agged[stor_agged.SetpointTemp1 > 0]

# COMMAND ----------

###ANALYSIS TIME###
#TOP LEVEL: WHAT'S RISKIEST?
froz_ship_agged.mech_temp_alarm_flag.mean()

# COMMAND ----------

froz_ship_agged.non_mech_temp_alarm_flag.mean()

# COMMAND ----------

froz_stor_agged.mech_temp_alarm_flag.mean()

# COMMAND ----------

froz_stor_agged.non_mech_temp_alarm_flag.mean()

# COMMAND ----------

fresh_ship_agged.mech_temp_alarm_flag.mean()

# COMMAND ----------

fresh_ship_agged.non_mech_temp_alarm_flag.mean()

# COMMAND ----------

fresh_stor_agged.mech_temp_alarm_flag.mean()

# COMMAND ----------

fresh_stor_agged.non_mech_temp_alarm_flag.mean()

# COMMAND ----------

from scipy.stats import kruskal,ttest_ind,mannwhitneyu,pearsonr,pointbiserialr,chi2_contingency,chisquare

# COMMAND ----------

# MAGIC %md # Ambient Temperature & failure rate
# MAGIC 
# MAGIC ## Continuous

# COMMAND ----------

#LOOKING AT AMBIENT TEMP VS ALARMS
corr,p = pointbiserialr(froz_ship_agged.AmbientTemp_max,froz_ship_agged.mech_temp_alarm_flag)
print('frozen shipments mech failure')
print('corr:',corr)
print('p:',p)

# COMMAND ----------

corr,p = pointbiserialr(froz_ship_agged.AmbientTemp_max,froz_ship_agged.non_mech_temp_alarm_flag)
print('frozen shipments non mech failure')
print('corr:',corr)
print('p:',p)

# COMMAND ----------

corr,p = pointbiserialr(fresh_ship_agged.AmbientTemp_max,fresh_ship_agged.mech_temp_alarm_flag)
print('fresh shipments mech failure')
print('corr:',corr)
print('p:',p)

# COMMAND ----------

corr,p = pointbiserialr(fresh_ship_agged.AmbientTemp_max,fresh_ship_agged.non_mech_temp_alarm_flag)
print('fresh shipments non mech failure')
print('corr:',corr)
print('p:',p)

# COMMAND ----------

corr,p = pointbiserialr(froz_stor_agged[froz_stor_agged.AmbientTemp_max.notnull()].AmbientTemp_mean,froz_stor_agged[froz_stor_agged.AmbientTemp_mean.notnull()].mech_temp_alarm_flag)
print('frozen storage mech failure')
print('corr:',corr)
print('p:',p)

# COMMAND ----------

corr,p = pointbiserialr(froz_stor_agged[froz_stor_agged.AmbientTemp_max.notnull()].AmbientTemp_mean,froz_stor_agged[froz_stor_agged.AmbientTemp_mean.notnull()].non_mech_temp_alarm_flag)
print('frozen storage non mech failure')
print('corr:',corr)
print('p:',p)

# COMMAND ----------

corr,p = pointbiserialr(fresh_stor_agged[fresh_stor_agged.AmbientTemp_max.notnull()].AmbientTemp_mean,fresh_stor_agged[fresh_stor_agged.AmbientTemp_mean.notnull()].mech_temp_alarm_flag)
print('fresh storage mech failure')
print('corr:',corr)
print('p:',p)

# COMMAND ----------

corr,p = pointbiserialr(fresh_stor_agged[fresh_stor_agged.AmbientTemp_max.notnull()].AmbientTemp_mean,fresh_stor_agged[fresh_stor_agged.AmbientTemp_mean.notnull()].non_mech_temp_alarm_flag)
print('fresh storage non mech failure')
print('corr:',corr)
print('p:',p)

# COMMAND ----------

# MAGIC %md # Ambient Temperature & failure rate
# MAGIC 
# MAGIC ## Binned

# COMMAND ----------

#now doing it binned
col = 'AmbientTemp_max'
conditions = [
    froz_ship_agged[col] < 0,
    (froz_ship_agged[col] >= 0) & (froz_ship_agged[col] < 10),
    (froz_ship_agged[col] >= 10) & (froz_ship_agged[col] < 20),
    (froz_ship_agged[col] >= 20) & (froz_ship_agged[col] < 30),
    (froz_ship_agged[col] >= 30)
]
bins = ['sub_0','0_10','10_20','20_30','30_plus']
froz_ship_agged['amb_temp_bin'] = np.select(conditions, bins, default=np.nan)

conditions = [
    froz_stor_agged[col] < 0,
    (froz_stor_agged[col] >= 0) & (froz_stor_agged[col] < 10),
    (froz_stor_agged[col] >= 10) & (froz_stor_agged[col] < 20),
    (froz_stor_agged[col] >= 20) & (froz_stor_agged[col] < 30),
    (froz_stor_agged[col] >= 30)
]
bins = ['sub_0','0_10','10_20','20_30','30_plus']
froz_stor_agged['amb_temp_bin'] = np.select(conditions, bins, default=np.nan)

conditions = [
    fresh_ship_agged[col] < 0,
    (fresh_ship_agged[col] >= 0) & (fresh_ship_agged[col] < 10),
    (fresh_ship_agged[col] >= 10) & (fresh_ship_agged[col] < 20),
    (fresh_ship_agged[col] >= 20) & (fresh_ship_agged[col] < 30),
    (fresh_ship_agged[col] >= 30)
]
bins = ['sub_0','0_10','10_20','20_30','30_plus']
fresh_ship_agged['amb_temp_bin'] = np.select(conditions, bins, default=np.nan)

conditions = [
    fresh_stor_agged[col] < 0,
    (fresh_stor_agged[col] >= 0) & (fresh_stor_agged[col] < 10),
    (fresh_stor_agged[col] >= 10) & (fresh_stor_agged[col] < 20),
    (fresh_stor_agged[col] >= 20) & (fresh_stor_agged[col] < 30),
    (fresh_stor_agged[col] >= 30)
]
bins = ['sub_0','0_10','10_20','20_30','30_plus']
fresh_stor_agged['amb_temp_bin'] = np.select(conditions, bins, default=np.nan)

# COMMAND ----------

for bin in bins:
    print(bin)
    bin_df = froz_ship_agged[froz_ship_agged.amb_temp_bin == bin]
    print('n samples:',len(bin_df.non_mech_temp_alarm_flag))
    print('alarm rate:',bin_df.non_mech_temp_alarm_flag.mean())

# COMMAND ----------

fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=froz_ship_agged.groupby('amb_temp_bin',as_index=False).non_mech_temp_alarm_flag.mean().reindex([4,0,1,2,3]),x='amb_temp_bin',y='non_mech_temp_alarm_flag')


# COMMAND ----------

for bin in bins:
    print(bin)
    bin_df = froz_stor_agged[froz_stor_agged.amb_temp_bin == bin]
    print('n samples:',len(bin_df.non_mech_temp_alarm_flag))
    print('alarm rate:',bin_df.non_mech_temp_alarm_flag.mean())

# COMMAND ----------

fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=froz_stor_agged.groupby('amb_temp_bin',as_index=False).non_mech_temp_alarm_flag.mean().reindex([4,0,1,2,3]),x='amb_temp_bin',y='non_mech_temp_alarm_flag')

# COMMAND ----------

for bin in bins:
    print(bin)
    bin_df = fresh_ship_agged[fresh_ship_agged.amb_temp_bin == bin]
    print('n samples:',len(bin_df.non_mech_temp_alarm_flag))
    print('alarm rate:',bin_df.non_mech_temp_alarm_flag.mean())

# COMMAND ----------

fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=fresh_ship_agged.groupby('amb_temp_bin',as_index=False).non_mech_temp_alarm_flag.mean().reindex([4,0,1,2,3]),x='amb_temp_bin',y='non_mech_temp_alarm_flag')

# COMMAND ----------

fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=pd.concat([fresh_stor_agged,fresh_ship_agged]).groupby('amb_temp_bin',as_index=False).mech_temp_alarm_flag.mean().reindex([4,0,1,2,3]),x='amb_temp_bin',y='mech_temp_alarm_flag')

# COMMAND ----------

fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=pd.concat([froz_stor_agged,froz_ship_agged]).groupby('amb_temp_bin',as_index=False).mech_temp_alarm_flag.mean().reindex([4,0,1,2,3]),x='amb_temp_bin',y='mech_temp_alarm_flag')

# COMMAND ----------

fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=pd.concat([froz_stor_agged,froz_ship_agged,fresh_stor_agged,fresh_ship_agged]).groupby('amb_temp_bin',as_index=False).mech_temp_alarm_flag.mean().reindex([4,0,1,2,3]),x='amb_temp_bin',y='mech_temp_alarm_flag')

# COMMAND ----------

for bin in bins:
    print(bin)
    bin_df = fresh_stor_agged[fresh_stor_agged.amb_temp_bin == bin]
    print('n samples:',len(bin_df.non_mech_temp_alarm_flag))
    print('alarm rate:',bin_df.non_mech_temp_alarm_flag.mean())

# COMMAND ----------

fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=fresh_stor_agged.groupby('amb_temp_bin',as_index=False).non_mech_temp_alarm_flag.mean().reindex([4,0,1,2,3]),x='amb_temp_bin',y='non_mech_temp_alarm_flag')

# COMMAND ----------

#making nice graphics for the deck
fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(y=pd.concat([froz_stor_agged,froz_ship_agged]).groupby('amb_temp_bin',as_index=False).non_mech_temp_alarm_flag.mean().reindex([4,0,1,2,3])['non_mech_temp_alarm_flag'],
            x=['Sub-0','0-10','10-20','20-30','30+'])
plt.xlabel('Maximum External Temperature, °C')
plt.ylabel('Proportion of Shipments with Temperature Excursion')
plt.title('Temperature Excursion Rate by External Temperature, Fresh Goods')


# COMMAND ----------

fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=pd.concat([fresh_stor_agged,fresh_ship_agged]).groupby('amb_temp_bin',as_index=False).non_mech_temp_alarm_flag.mean().reindex([4,0,1,2,3]),x='amb_temp_bin',y='non_mech_temp_alarm_flag')
plt.xlabel('Maximum External Temperature')
plt.xlabel('Proportion of Shipments with Alarm')

# COMMAND ----------

# MAGIC %md # Failure Rate by Model

# COMMAND ----------

#BY MODEL
top_models = ['X4 7500','X4 7300','X4 7300 ADE','Vector 8500','Vector 8500, 8600MT']
print('froz_ship_agged')
for model in top_models:
    print(model)
    curr_model_df = froz_ship_agged[froz_ship_agged.model == model]
    print('# of shipments:',len(curr_model_df.non_mech_temp_alarm_flag))
    print('alarm rate:',curr_model_df.non_mech_temp_alarm_flag.mean())

print('froz_stor_agged')
for model in top_models:
    print(model)
    curr_model_df = froz_stor_agged[froz_stor_agged.model == model]
    print('# of shipments:',len(curr_model_df.non_mech_temp_alarm_flag))
    print('alarm rate:',curr_model_df.non_mech_temp_alarm_flag.mean())
    
print('fresh_ship_agged')
for model in top_models:
    print(model)
    curr_model_df = fresh_ship_agged[fresh_ship_agged.model == model]
    print('# of shipments:',len(curr_model_df.non_mech_temp_alarm_flag))
    print('alarm rate:',curr_model_df.non_mech_temp_alarm_flag.mean())
    
print('fresh_stor_agged')
for model in top_models:
    print(model)
    curr_model_df = fresh_stor_agged[fresh_stor_agged.model == model]
    print('# of shipments:',len(curr_model_df.non_mech_temp_alarm_flag))
    print('alarm rate:',curr_model_df.non_mech_temp_alarm_flag.mean())

# COMMAND ----------

def plot_model_comp(df,col):
    curr_model_df = df[df.model.isin(top_models)]
    curr_model_df.replace({'Vector 8500, 8600MT':'Vector 8600MT'})
    aaa = curr_model_df.groupby('model',as_index=False).agg({col:'mean'})
    fig, ax = plt.subplots(figsize=(12,6))
    sns.barplot(data=aaa,y=col,x='model')

plot_model_comp(froz_ship_agged,'mech_temp_alarm_flag')

# COMMAND ----------

plot_model_comp(froz_ship_agged,'non_mech_temp_alarm_flag')

# COMMAND ----------

plot_model_comp(froz_stor_agged,'mech_temp_alarm_flag')

# COMMAND ----------

plot_model_comp(froz_stor_agged,'non_mech_temp_alarm_flag')

# COMMAND ----------

plot_model_comp(fresh_ship_agged,'mech_temp_alarm_flag')

# COMMAND ----------

plot_model_comp(fresh_ship_agged,'non_mech_temp_alarm_flag')

# COMMAND ----------

plot_model_comp(fresh_stor_agged,'mech_temp_alarm_flag')

# COMMAND ----------

plot_model_comp(fresh_stor_agged,'non_mech_temp_alarm_flag')

# COMMAND ----------

#making some graphics for the deck
curr_model_df = pd.concat([froz_ship_agged,froz_stor_agged,fresh_ship_agged,fresh_stor_agged])
curr_model_df = curr_model_df[curr_model_df.model.isin(top_models)]
curr_model_df = curr_model_df.replace({'Vector 8500':'Vector 8500MT','Vector 8500, 8600MT':'Vector 8500'})
aaa = curr_model_df.groupby('model',as_index=False).agg({'mech_temp_alarm_flag':'mean'})
fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=aaa,y='mech_temp_alarm_flag',x='model')
plt.xlabel('Model')
plt.ylabel('Rate of Mechanical Failure Causing Temp Excursion')
plt.title('Mechanical Failure Rate by Model')

# COMMAND ----------

# MAGIC %md # Shipment Length

# COMMAND ----------

###SHIPMENT LENGTH ANALYSIS
corr, p = pointbiserialr(froz_ship_agged.length.dt.total_seconds(),froz_ship_agged.mech_temp_alarm_flag)
print('overall corr:',corr)
print('overall p:',p)

# COMMAND ----------

corr, p = pointbiserialr(froz_ship_agged.length.dt.total_seconds(),froz_ship_agged.non_mech_temp_alarm_flag)
print('overall corr:',corr)
print('overall p:',p)

# COMMAND ----------

corr, p = pointbiserialr(froz_stor_agged.length.dt.total_seconds(),froz_stor_agged.mech_temp_alarm_flag)
print('overall corr:',corr)
print('overall p:',p)

# COMMAND ----------

corr, p = pointbiserialr(froz_stor_agged.length.dt.total_seconds(),froz_stor_agged.non_mech_temp_alarm_flag)
print('overall corr:',corr)
print('overall p:',p)

# COMMAND ----------

corr, p = pointbiserialr(fresh_ship_agged.length.dt.total_seconds(),fresh_ship_agged.mech_temp_alarm_flag)
print('overall corr:',corr)
print('overall p:',p)

# COMMAND ----------

corr, p = pointbiserialr(fresh_ship_agged.length.dt.total_seconds(),fresh_ship_agged.non_mech_temp_alarm_flag)
print('overall corr:',corr)
print('overall p:',p)

# COMMAND ----------

corr, p = pointbiserialr(fresh_stor_agged.length.dt.total_seconds(),fresh_stor_agged.mech_temp_alarm_flag)
print('overall corr:',corr)
print('overall p:',p)

# COMMAND ----------

corr, p = pointbiserialr(fresh_stor_agged.length.dt.total_seconds(),fresh_stor_agged.non_mech_temp_alarm_flag)
print('overall corr:',corr)
print('overall p:',p)

# COMMAND ----------

# MAGIC %md # Mechancial age

# COMMAND ----------

#MECHANICAL AGE ANALYSIS
for col in ['EngineRunHours','SwitchOnHours']:
    print(col,'correlation')
    corr,p = pearsonr(froz_ship_agged[col],froz_ship_agged.mech_temp_alarm_flag)
    print('corr',corr)
    print('p',p)

# COMMAND ----------

for col in ['EngineRunHours','SwitchOnHours']:
    print(col,'correlation')
    corr,p = pearsonr(froz_ship_agged[col],froz_ship_agged.non_mech_temp_alarm_flag)
    print('corr',corr)
    print('p',p)

# COMMAND ----------

for col in ['EngineRunHours','SwitchOnHours']:
    print(col,'correlation')
    corr,p = pearsonr(froz_stor_agged[col],froz_stor_agged.mech_temp_alarm_flag)
    print('corr',corr)
    print('p',p)

# COMMAND ----------

for col in ['EngineRunHours','SwitchOnHours']:
    print(col,'correlation')
    corr,p = pearsonr(froz_stor_agged[col],froz_stor_agged.non_mech_temp_alarm_flag)
    print('corr',corr)
    print('p',p)

# COMMAND ----------

for col in ['EngineRunHours','SwitchOnHours']:
    print(col,'correlation')
    corr,p = pearsonr(fresh_ship_agged[col],fresh_ship_agged.mech_temp_alarm_flag)
    print('corr',corr)
    print('p',p)

# COMMAND ----------

for col in ['EngineRunHours','SwitchOnHours']:
    print(col,'correlation')
    corr,p = pearsonr(fresh_ship_agged[col],fresh_ship_agged.non_mech_temp_alarm_flag)
    print('corr',corr)
    print('p',p)

# COMMAND ----------

for col in ['EngineRunHours','SwitchOnHours']:
    print(col,'correlation')
    corr,p = pearsonr(fresh_stor_agged[col],fresh_stor_agged.mech_temp_alarm_flag)
    print('corr',corr)
    print('p',p)

# COMMAND ----------

for col in ['EngineRunHours','SwitchOnHours']:
    print(col,'correlation')
    corr,p = pearsonr(fresh_stor_agged[col],fresh_stor_agged.non_mech_temp_alarm_flag)
    print('corr',corr)
    print('p',p)

# COMMAND ----------

# MAGIC %md # Company Leasee

# COMMAND ----------

###BY COMPANY LEASEE
trimmed_mapping = mapping[(mapping.FleetName != 'A M Cold Storage and Trailer Leasing') &
                          (mapping.FleetName != 'NATT - All Assets - 10/11') &
                          (mapping.FleetName != '3G eSolutions') &
                          (mapping.FleetName != 'Test Dashboard Fleet')]

# non_natt = trimmed_mapping[trimmed_mapping.FleetName != 'NATT - All Assets - 10/11'].drop_duplicates(subset='AssetName',keep='first')
# natt = trimmed_mapping[~trimmed_mapping.AssetName.isin(non_natt.AssetName.unique())]
# trimmed_mapping = pd.concat([natt,non_natt])

# COMMAND ----------

#lots of different UPS locations listed separately, so combining them to increase sample size
trimmed_mapping['FleetName'] = np.where(trimmed_mapping.FleetName.apply(lambda x:x[:3] == 'UPS'),'UPS',trimmed_mapping.FleetName)

# COMMAND ----------

#quick n dirty cleaning of re-assigned assets
trimmed_mapping = trimmed_mapping.drop_duplicates('AssetName',keep='first')

# COMMAND ----------

#still looking at very small sample size
trimmed_mapping.FleetName.value_counts(dropna=False)

# COMMAND ----------

#but let's plot em anyways
top_six = pd.merge(froz_ship_agged,trimmed_mapping[trimmed_mapping.FleetName.isin(trimmed_mapping.FleetName.value_counts().index[:6])],on='AssetName',how='inner')
agged = top_six.groupby('FleetName',as_index=False).agg({'ship_id':'count','mech_temp_alarm_flag':'mean'})
fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=agged,y='mech_temp_alarm_flag',x='FleetName')

# COMMAND ----------

top_six = pd.merge(froz_ship_agged,trimmed_mapping[trimmed_mapping.FleetName.isin(trimmed_mapping.FleetName.value_counts().index[:6])],on='AssetName',how='inner')
agged = top_six.groupby('FleetName',as_index=False).agg({'ship_id':'count','non_mech_temp_alarm_flag':'mean'})
fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=agged,y='non_mech_temp_alarm_flag',x='FleetName')

# COMMAND ----------

top_six = pd.merge(froz_stor_agged,trimmed_mapping[trimmed_mapping.FleetName.isin(trimmed_mapping.FleetName.value_counts().index[:6])],on='AssetName',how='inner')
agged = top_six.groupby('FleetName',as_index=False).agg({'ship_id':'count','mech_temp_alarm_flag':'mean'})
fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=agged,y='mech_temp_alarm_flag',x='FleetName')

# COMMAND ----------

top_six = pd.merge(froz_stor_agged,trimmed_mapping[trimmed_mapping.FleetName.isin(trimmed_mapping.FleetName.value_counts().index[:6])],on='AssetName',how='inner')
agged = top_six.groupby('FleetName',as_index=False).agg({'ship_id':'count','non_mech_temp_alarm_flag':'mean'})
fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=agged,y='non_mech_temp_alarm_flag',x='FleetName')

# COMMAND ----------

top_six = pd.merge(fresh_ship_agged,trimmed_mapping[trimmed_mapping.FleetName.isin(trimmed_mapping.FleetName.value_counts().index[:6])],on='AssetName',how='inner')
agged = top_six.groupby('FleetName',as_index=False).agg({'ship_id':'count','mech_temp_alarm_flag':'mean'})
fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=agged,y='mech_temp_alarm_flag',x='FleetName')


# COMMAND ----------

top_six = pd.merge(fresh_ship_agged,trimmed_mapping[trimmed_mapping.FleetName.isin(trimmed_mapping.FleetName.value_counts().index[:6])],on='AssetName',how='inner')
agged = top_six.groupby('FleetName',as_index=False).agg({'ship_id':'count','non_mech_temp_alarm_flag':'mean'})
fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=agged,y='non_mech_temp_alarm_flag',x='FleetName')

# COMMAND ----------

top_six = pd.merge(fresh_stor_agged,trimmed_mapping[trimmed_mapping.FleetName.isin(trimmed_mapping.FleetName.value_counts().index[:6])],on='AssetName',how='inner')
agged = top_six.groupby('FleetName',as_index=False).agg({'ship_id':'count','mech_temp_alarm_flag':'mean'})
fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=agged,y='mech_temp_alarm_flag',x='FleetName')

# COMMAND ----------

top_six = pd.merge(fresh_stor_agged,trimmed_mapping[trimmed_mapping.FleetName.isin(trimmed_mapping.FleetName.value_counts().index[:6])],on='AssetName',how='inner')
agged = top_six.groupby('FleetName',as_index=False).agg({'ship_id':'count','non_mech_temp_alarm_flag':'mean'})
fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=agged,y='non_mech_temp_alarm_flag',x='FleetName')

# COMMAND ----------

# MAGIC %md # Mechanical Age Plots & Data for Deck

# COMMAND ----------

#plotting some more mechanical age charts for the deck

def plot_age_bins_mech(df,model='q'):
    col = 'SwitchOnHours'
    conditions = [
        df[col] < 1000,
        (df[col] >= 1000) & (df[col] < 2000),
        (df[col] >= 2000) & (df[col] < 3000),
        (df[col] >= 3000) & (df[col] < 4000),
        (df[col] >= 4000) & (df[col] < 5000),
        (df[col] >= 5000) & (df[col] < 6000),
        (df[col] >= 5000) & (df[col] < 7000),
        (df[col] >= 6000) & (df[col] < 8000),
        (df[col] >= 7000) & (df[col] < 9000),
        (df[col] >= 9000) & (df[col] < 10000),
        (df[col] >= 10000)
    ]
    bins = ['< 1','1-2','2-3','3-4','4-5','5-6','6-7','7-8','8-9','9-10','10+']
    df['age_bin'] = np.select(conditions, bins, default=np.nan)
    
    display(df.groupby('age_bin',as_index=False).agg({'ship_id':'count','mech_temp_alarm_flag':'mean'}).reindex([10,0,2,3,4,5,6,7,8,9,1]))
    
    fig, ax = plt.subplots(figsize=(12,6))
    sns.barplot(data=df.groupby('age_bin',as_index=False).agg({'ship_id':'count','mech_temp_alarm_flag':'mean'})
                .reindex([10,0,2,3,4,5,6,7,8,9,1]),x='age_bin',y='mech_temp_alarm_flag')
    
    plt.xlabel('Operational Hours (Thousands)')
    plt.ylabel('Proportion of Shipments with Mechanical Failure Alarm')
    plt.title('Mechanical Failure by Mechanical Age')
    
    

# COMMAND ----------

plot_age_bins_mech(froz_ship_agged,model='q')

# COMMAND ----------

plot_age_bins_mech(froz_stor_agged)

# COMMAND ----------

plot_age_bins_mech(fresh_ship_agged)

# COMMAND ----------

plot_age_bins_mech(fresh_stor_agged)

# COMMAND ----------

plot_age_bins_mech(pd.concat([fresh_stor_agged,fresh_ship_agged,froz_stor_agged,froz_ship_agged]),model='Vector 8500, 8600MT')

# COMMAND ----------

fresh_ship_agged.model.value_counts()

# COMMAND ----------

aaa = pd.concat([fresh_stor_agged,fresh_ship_agged,froz_stor_agged,froz_ship_agged])
plot_age_bins_mech(aaa,model='Vector 8500')

# COMMAND ----------

col = 'SwitchOnHours'
conditions = [
    aaa[col] < 2000,
    (aaa[col] >= 2000) & (aaa[col] < 4000),
    (aaa[col] >= 4000) & (aaa[col] < 6000),
    (aaa[col] >= 6000) & (aaa[col] < 8000),
    (aaa[col] >= 8000) & (aaa[col] < 10000),
    (aaa[col] >= 10000)
]
bins = ['< 2','2-4','4-6','6-8','8-10','10+']
aaa['age_bin'] = np.select(conditions, bins, default=np.nan)

top_models = ['X4 7500','X4 7300','X4 7300 ADE','Vector 8500','Vector 8500, 8600MT']

aaa_agg = aaa[aaa.model.isin(['Vector 8500, 8600MT'])].groupby(['model','age_bin'],as_index=False).agg({'ship_id':'count','mech_temp_alarm_flag':'mean'})

fig, ax = plt.subplots(figsize=(12,6))
sns.barplot(data=aaa_agg.reindex([5,1,2,3,4,0]),x='age_bin',y='mech_temp_alarm_flag')

plt.xlabel('Operational Hours (Thousands)')
plt.ylabel('Proportion of Shipments with Mechanical Failure Alarm')
plt.title('Mechanical Failure by Mechanical Age')

