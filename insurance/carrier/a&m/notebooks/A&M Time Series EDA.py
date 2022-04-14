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
recreate_ts = True
recreate_master = True
recreate_agged = True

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

# MAGIC %md # Load time series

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
    #ts.to_pickle('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_split_alarm_ts.p')

else : 
    #ts = pd.read_pickle('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_split_alarm_ts.p')
    pass

ts_rows, ts_cols = ts.shape    
print(f"Time series data loaded with {ts_rows} rows and {ts_cols} columns")

# COMMAND ----------

#spark_ts
#check if asset id and asset name are unique
from pyspark.sql import functions as f
from pyspark.sql.functions import lit, col

def unique_idx_spark (df, cols) : 
    df_agg = (
        df
        .withColumn('counter', lit(1))
        .groupby(cols)
        .agg(
            f.sum('counter').alias('cnt')
        )
        .sort(col('cnt').desc())
        .filter(col('cnt') > 1)
    )
    
    return df_agg

def get_counts() :
    pass

cols_check = ['AssetName','AssetID']
df_check = spark_ts.select(cols_check).distinct()

test_df = unique_idx_spark(df_check, cols_check)
if test_df.count() > 0 : 
    print("Index is not unique for assets")
else : 
    print("Index is unique for assets")

# COMMAND ----------

# MAGIC %md Asset Name and Asset ID are perfectly correlated in data set

# COMMAND ----------

def get_counts(df, field) : 
    aggdf = unique_idx_spark(df, field) 
    aggpd = aggdf.toPandas()
    
    print("\n"*3)
    print(f"Top values for {field}")
    print("\n")
    print(aggpd)

interested_fields = ['EventType','DeviceID','TruControlSystemType','PowerStatus','PowerSource','ControlMode','DoorOpen','EngineSpeed','UnitStatus','PowerControlMode']
filtered_df = spark_ts.filter(col('EventType').isin(['SingleTempCarrier(Schedule)','MultiTempCarrier(Schedule)']))
for c in interested_fields : 
    get_counts(filtered_df, c)

# COMMAND ----------

# MAGIC %md ### Ideas/thoughts/questions
# MAGIC 
# MAGIC TruControlSystemType - What are these different values? (APV, ADV, Carrier APX, Carrier Advance)
# MAGIC 
# MAGIC PowerStatus = why are they off? (what is off?)
# MAGIC 
# MAGIC PowerSource - could different power sources influence outcome? 
# MAGIC 
# MAGIC What are the different ControlModes? (Start/Stop vs Continuous), what does it mean for N/A? is that associated with another field (like diagnostic check? )
# MAGIC 
# MAGIC Engine - does this propell?
# MAGIC 
# MAGIC Distance - from where? 
# MAGIC 
# MAGIC PowerControlMode - what is this? 
# MAGIC 
# MAGIC Set point temp - why are there 3? 

# COMMAND ----------

# MAGIC %md # Split assets DF
# MAGIC 
# MAGIC make sure it is sorted by time
# MAGIC 
# MAGIC My understanding - 
# MAGIC 
# MAGIC change index when time lag greater than max_gap, temperature setting is changed, control mode is changed, event type is changed
# MAGIC 
# MAGIC set to shipment if it moves more than 500 units? 
# MAGIC 
# MAGIC Need to see some examples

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

asset_example = '195307S'
ts[ts.AssetName==asset_example].shape

# COMMAND ----------

df = ts[ts.AssetName==asset_example]
df = df[df.Latitude!=0]
df = df.sort_values('EventDateTimeUTC').reset_index(drop=True)
gdf = gpd.GeoDataFrame(geometry=gpd.points_from_xy(df.Longitude, df.Latitude),
                               crs="EPSG:4326").to_crs("EPSG:2163")
df['distance_from_previous'] = gdf.distance(gdf.shift(1))

# COMMAND ----------

df['distance_from_previous'].hist(bins=3000,)
plt.xlim((0,200))

# COMMAND ----------

splt = split_asset_df(asset_example, df, max_gap = '0 days 12:05:00', min_shipment_length = '0 days 2:05:00')
splt

# COMMAND ----------

splt.seg_id.value_counts().hist()

# COMMAND ----------

# MAGIC %md 
# MAGIC shipments lasting 3 days, do they stop/start? does that make sense?
# MAGIC 
# MAGIC Storage periods less than an hour - exclude those? 

# COMMAND ----------

gf = ['seg_type','seg_id']
sf = ['EventDateTimeUTC']
all_segs = splt[gf + sf].groupby(gf).agg(['min','max']).reset_index()
all_segs.columns = gf + ['start_datetime','end_datetime']

all_segs['elapsed_time'] = all_segs['end_datetime']-all_segs['start_datetime']
all_segs

# COMMAND ----------

all_segs[all_segs['seg_type']=='st']

# COMMAND ----------

# MAGIC %md # Check saved file to see if true

# COMMAND ----------

master_split = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_sh_st_split.p')

# COMMAND ----------

master_split[master_split['seg_id']=='195307S_st20']

# COMMAND ----------

master_split[master_split['seg_id']=='195307S_st3']

# COMMAND ----------

# MAGIC %md # Keep reviewing types of failures

# COMMAND ----------


