# Databricks notebook source
# MAGIC %pip install geopandas

# COMMAND ----------

# MAGIC %pip install fastparquet

# COMMAND ----------

#note: if running with the entire ts, run on single-node-large cluster. else, can run on smaller cluster

import pandas as pd
import fastparquet
import numpy as np 
import os
#import mlflow
from collections import defaultdict
import geopandas as gpd
from shapely.geometry import Point
from pyspark.sql import SQLContext

import matplotlib
import seaborn as sns
sns.set()
#plt.rcParams['axes.facecolor'] = 'white'
import warnings
warnings.filterwarnings("ignore")
from pyspark.sql import functions as f
from pyspark.sql.functions import lit, col
#from mlflow import log_metric, log_param, log_artifacts
pd.set_option('max_rows', 200)


pd.set_option('display.max_columns', None)

#controls for re-creating vs loading previously computed dataframes
recreate_ts = False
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

    #filter down to just alarm cols # automate this  w/ a list comp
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
    ts.to_pickle('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_split_alarm_ts.p')

else : 
    ts = pd.read_pickle('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_split_alarm_ts.p')
    pass

ts_rows, ts_cols = ts.shape    
print(f"Time series data loaded with {ts_rows} rows and {ts_cols} columns")

# COMMAND ----------

#log_artifacts('ts' , ts)

# COMMAND ----------

#spark_ts
#check if asset id and asset name are unique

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
if recreate_ts : 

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
if recreate_ts : 

    filtered_df = spark_ts.filter(col('EventType').isin(['SingleTempCarrier(Schedule)','MultiTempCarrier(Schedule)']))
    for c in interested_fields : 
        get_counts(filtered_df, c)
else : 
    filtered_df = spark.createDataFrame(ts).filter(col('EventType').isin(['SingleTempCarrier(Schedule)','MultiTempCarrier(Schedule)']))
    for c in interested_fields : 
        get_counts(filtered_df, c)

# COMMAND ----------

# MAGIC %md ### Ideas/thoughts/questions
# MAGIC 
# MAGIC TruControlSystemType - What are these different values? (APV, ADV, Carrier APX, Carrier Advance) A: doesn't matter
# MAGIC 
# MAGIC PowerStatus = why are they off? (what is off?) (reefer is off but still recording)
# MAGIC 
# MAGIC PowerSource - could different power sources influence outcome? vector is only electric, all other are not (motor only) but vector is most often supplied by diesel (can be plugged in) "shore power"
# MAGIC 
# MAGIC What are the different ControlModes? (Start/Stop vs Continuous), what does it mean for N/A? is that associated with another field (like diagnostic check? ) cont - always on, always trying to maintain constant temp. start stop - has a max and target, more efficient but a bit riskier. cont used for frozen, more sensitive goods. start stop used for others. we don't have access to band & how far it has to go over to get to excursion
# MAGIC 
# MAGIC Engine - does this propell? refrigerator speed
# MAGIC 
# MAGIC return air/supply air - supply is cold - should cycle through container to return air (probably higher) . ambient temp what is outside
# MAGIC 
# MAGIC Distance - from where? didn't use because now we have GPS
# MAGIC 
# MAGIC 
# MAGIC PowerControlMode - what is this? how are settings set (trucker, remote from HQ, don't have option)
# MAGIC 
# MAGIC Set point temp - why are there 3? (single temp reading, multi temp reading) most configured to have 1 container (special ones for multi temp (MT))
# MAGIC 
# MAGIC Single temp & multi temp - want to look at just the regularly scheduled readings to split temp then take all data

# COMMAND ----------

# MAGIC %md # Split assets DF
# MAGIC 
# MAGIC make sure it is sorted by time
# MAGIC 
# MAGIC My understanding - 
# MAGIC 
# MAGIC change index when time lag greater than max_gap, temperature setting is changed, control mode is changed, event type is changed
# MAGIC 
# MAGIC set to shipment if it moves more than 500 units? (m)
# MAGIC 
# MAGIC Need to see some examples
# MAGIC 
# MAGIC could we stitch shorter segments together? 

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
    asset_df.sort_values('EventDateTimeUTC', inplace=True)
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
        for n in range(1,len(change_ix) - 1): # does index cover both DFs? index only based on singletemp/multitemp, so will curr_seg_plus have all others? 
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

from sklearn.cluster import DBSCAN

def split_asset_df_kde(asset,
                       asset_df,
                       dbscan_eps,
                       dbscan_minpts, 
                       min_shipment_length, 
                       min_storage_length, 
                       min_excursion_pts,
                       distance_param=500
                      ) :
    '''
    Takes in ts df of one asseet and splits it into logical shipments
    Uses DBSCAN to leverage KDE to split based on density of points in time
    outlier cluster (label -1) points will be thrown out
    kwargs:
    asset -- str; asset name
    asset_df -- dataframe; asset time series df
    dbscan_eps -- epsilon parameter to determine if point is neighbor of other point (in HOURS)
    dbscan_minpts -- minimum number of points to form a cluster in dbscan alg
    min_shipment_length -- str in format 'D days HH:MM:SS'; minimum allowed length of a shipment
    min_storage_length -- str in format 'D days HH:MM:SS'; minimum length allowed for shipment
    min_excursion_pts -- minimum number of points needed to consider a shipment/storage - additional control parameter to ensure a representative sample is collected 
    distance_param -- parameter to determine whether shipment or storage (does it move more than x meters, default x 500)
    '''
    
    assert asset_df['AssetName'].values[0] == asset, "Asset name doesn't match data frame"
    
    split_df = pd.DataFrame()
    
    #remove all readings w/o temperature
    asset_df = asset_df[asset_df.SetpointTemp1.notnull()]
    asset_df.sort_values('EventDateTimeUTC', inplace=True)
    asset_df.reset_index(drop=True,inplace=True)
    #create additional ts df of just regularly scheduled readings (we'll use asset_ts_df to divide it into segments,
    #then loop back and include non-regularly scheduled readings (eg alarm-triggered readings) in our final segments)
    
    asset_df.drop_duplicates(subset=['EventDateTimeUTC','EventType'],inplace=True)
    
    def _hours_from_start(df, utc_time) : 
        """
        function to add hours from first instance column
        """
        timestamp = df[utc_time].map(pd.Timestamp.timestamp)
        mintime = np.min(timestamp)
        timestamp -= mintime
        timestamphours = timestamp / 3600
        return timestamphours
    
    # create new field hours_since to group time series data into 'near' groupings
    asset_df['hours_since'] = _hours_from_start(asset_df, 'EventDateTimeUTC')
    
    dbscan = DBSCAN(dbscan_eps, dbscan_minpts, )
    
    # use dbscan to get KDE of hours since and find 'near' times
    X_dbscan = asset_df['hours_since'].values
    n_X = X_dbscan.shape[0]
    
    try : 

        X_dbscan = X_dbscan.reshape((n_X, 1))

        dbscan.fit(X_dbscan)

        cluster_labels = dbscan.labels_

        asset_df['cluster_label'] = cluster_labels

        # remove outlier cluster entirely
        asset_df = asset_df[asset_df['cluster_label'] != -1]

        nonoutlier_cluster_labels = np.unique(asset_df['cluster_label'])

        if len(asset_df) > 0 and len(nonoutlier_cluster_labels) > 0 : 

            asset_df['lag'] = asset_df.EventDateTimeUTC - asset_df.EventDateTimeUTC.shift(1)

            asset_df['lag'].replace({pd.NaT : pd.Timedelta('0 days 00:00:01')})

            # Should you do the same splitting based on changes in setpoint/event/etc.?
            #counters for segment ids
            ship_counter = 0
            stor_counter = 0
            uk_counter = 0

            for cn in nonoutlier_cluster_labels :

                subdf = asset_df[asset_df['cluster_label'] == cn]
                mintime, maxtime = np.min(subdf['EventDateTimeUTC']), np.max(subdf['EventDateTimeUTC'])
                mean_movement = subdf['distance_from_previous'].mean()

                if len(subdf) > min_excursion_pts : 

                    if (
                        (maxtime - mintime) > pd.Timedelta(min_shipment_length) 
                        and mean_movement > distance_param # find a better way to do this
                    ) : 
                        segtype = 'sh'
                        subdf['seg_id'] = '_'.join([asset, segtype, repr(ship_counter)])
                        subdf['seg_type'] = segtype
                        ship_counter += 1

                    elif (
                        (maxtime - mintime) > pd.Timedelta(min_storage_length) 
                        and mean_movement <= distance_param
                    ) :
                        segtype = 'st'
                        subdf['seg_id'] = '_'.join([asset, segtype, repr(ship_counter)])
                        subdf['seg_type'] = segtype
                        stor_counter += 1

                    else : 
                        segtype = 'uk'
                        subdf['seg_id'] = '_'.join([asset, segtype, repr(ship_counter)])
                        subdf['seg_type'] = segtype
                        uk_counter += 1

                    split_df = pd.concat([split_df, subdf])
        else : 
            print(f"{asset} has no splits")
    except : 
        print(f"{asset} cannot cluster")
    return split_df
        
            
    
def split_whole_kde_df(df,
                       dbscan_eps,
                       dbscan_minpts,
                       min_shipment_length,
                       min_storage_length,
                       min_excursion_pts,
                       distance_param
                      ):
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
        shipment_asset_df = split_asset_df_kde(asset 
                                               , asset_df
                                               , dbscan_eps
                                               , dbscan_minpts
                                               , min_shipment_length
                                               , min_storage_length
                                               , min_excursion_pts
                                               , distance_param)
        master = pd.concat([master,shipment_asset_df])
    return master    
    
#ex_split = split_asset_df_kde('195307S',
#                               df,
#                               4,
#                               10, 
#                               '0 days 2:05:00', 
#                               '0 days 2:05:00', 
#                               4)

# COMMAND ----------

recreate_master = True
recreate_asset = False
if recreate_master : 
    if recreate_asset : 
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
        master.to_pickle('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_split_alarm_ts_distance.p')
    else : 
        master = pd.read_pickle('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_split_alarm_ts_distance.p')
    
    master_nrow, master_ncol = master.shape
    print(f"Master created with {master_nrow} rows & {master_ncol} columns")
    
    
    #now split all the time series (again, takes about 3 hours)
    master_split = split_whole_kde_df(master
                                      ,dbscan_eps = 4
                                      , dbscan_minpts = 10
                                      , min_shipment_length = '0 days 2:05:00'
                                      , min_storage_length = '0 days 2:05:00'
                                      , min_excursion_pts = 5
                                      , distance_param=500)
    
    #save it
    master_split.to_pickle('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_sh_st_split.p')
    
else : 
    #master = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_split_alarm_ts_distance.p')
    master_split = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_sh_st_split.p')
    
ms_rows, ms_cols = master_split.shape
print(f"Master split data frame loaded with {ms_rows} rows and {ms_cols} columns")

# COMMAND ----------

# MAGIC %md # Turn to Parquet files so you can compare in Spark

# COMMAND ----------

def pickle_to_parquet(base_path, pickle_file, parquet_file) : 
    pd_df = pd.read_pickle(os.path.join(base_path, pickle_file)) 
    print(f"{pickle_file} loaded")
    pd_df.to_parquet(os.path.join(base_path, parquet_file), engine='auto')
    print(f"{parquet_file} saved")
    del pd_df

try : 
    del master
    del master_split
except : 
    pass
    
base_path = '/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/'

pickle_to_parquet(base_path, 'carrier_split_alarm_ts_distance.p', 'carrier_split_alarm_ts_distance_parquet')
pickle_to_parquet(base_path, 'carrier_sh_st_split.p', 'carrier_sh_st_split_parquet')

# COMMAND ----------

base_path = '/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/'
pickle_file = 'carrier_sh_st_split.p'
parquet_file = 'carrier_sh_st_split_parquet'
pd_df = pd.read_pickle(os.path.join(base_path, pickle_file)) 
pd_df.dtypes

# COMMAND ----------

pd_df['lag'] / np.timedelta64(1, 's')

# COMMAND ----------

pd_df['lag'] = pd_df['lag'] / np.timedelta64(1, 's')
pd_df.to_parquet(os.path.join(base_path, parquet_file), engine='auto')

# COMMAND ----------

pd_df.info(verbose=False, memory_usage=True)

# COMMAND ----------

def files_under(fp) : 
    """
    fp - path that starts with '/' 
    dbutils will precede path with dbfs:
    outputs all subdirectories/files contained in fp 
    """
    assert fp.startswith('/')
    fi_list = dbutils.fs.ls(fp)
    file_folder = [i.path for i in fi_list]
    return file_folder
files_under('/FileStore/shared_uploads/pnormile@parsyl.com/')

# COMMAND ----------

'/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_split_alarm_ts_distance.p'

# COMMAND ----------

def seg_minmax(split_df) : 
    gf = ['seg_id']
    sf = ['EventDateTimeUTC']
    gbdf = split_df[gf + sf].groupby(gf).agg(['min','max']).reset_index()
    gbdf.columns = gf + [x+sf[0] for x in ['min_','max_']]
    gbdf.sort_values('min_EventDateTimeUTC', inplace=True)
    gbdf['time_since_last'] = gbdf['min_EventDateTimeUTC'] - gbdf['max_EventDateTimeUTC'].shift(1)
    return gbdf
seg_minmax(ex_split)


# COMMAND ----------

cols = ['EventType','EventDateTimeUTC','cluster_label','distance_from_previous','PowerStatus','PowerSource','ControlMode','Comp1OperatingMode','DoorOpen','SwitchOnHours',
        'EngineRunHours','SetpointTemp1','AlarmCodes','FuelLevel','UnitStatus','Latitude','Longitude'
       ]
ex_split[ex_split['seg_id'].isin(['195307S_sh_18','195307S_sh_19'])][cols]

# COMMAND ----------

asset_example = '195307S'
asset_ex_df = ts[ts.AssetName==asset_example]
asset_ex_df.reset_index(drop=True,inplace=True)
asset_ex_df['EventDateTimeUTC'].is_monotonic

# COMMAND ----------

df = ts[ts.AssetName==asset_example]
df = df[df.Latitude!=0]
df = df.sort_values('EventDateTimeUTC').reset_index(drop=True)
gdf = gpd.GeoDataFrame(geometry=gpd.points_from_xy(df.Longitude, df.Latitude),
                               crs="EPSG:4326").to_crs("EPSG:2163")
df['distance_from_previous'] = gdf.distance(gdf.shift(1))

# COMMAND ----------

plt.plot(df['EventDateTimeUTC'], df['AmbientTemp'])
plt.show()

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
# MAGIC they do, they sleep (stuff often loaded and sit for 12 hours, move, sit for 12 hours)  how are they counted? who's responsibility is it as insurer? useful for knowing cause/blame & risk management
# MAGIC 
# MAGIC periods of non-movement at beginning, overnight, and end
# MAGIC 
# MAGIC Storage periods less than an hour - exclude those? 

# COMMAND ----------

from sklearn.cluster import DBSCAN
from sklearn.neighbors import KernelDensity


#df['EventDateTimeUTC'].hist(bins=100)

dbscan = DBSCAN(eps=5, min_samples=10)
#
X = df['EventDateTimeUTC'].map(pd.Timestamp.timestamp).values
n_samples = X.shape[0]
xmin = np.min(X)
X -= xmin
X /= 3600
X = X.reshape((n_samples,1))
dbscan.fit(X)
np.unique(dbscan.labels_)
pd.Series(dbscan.labels_).value_counts(sort=False)

# COMMAND ----------

len(df['seg_id'].unique())

# COMMAND ----------

plt.figure(figsize=(40,25))
sns.scatterplot(x = 'EventDateTimeUTC', y = 'distance_from_previous', hue = dbscan.labels_, data = df)

# COMMAND ----------

gf = ['seg_type','seg_id']
sf = ['EventDateTimeUTC']
all_segs = splt[gf + sf].groupby(gf).agg(['min','max','count']).reset_index()
all_segs.columns = gf + ['start_datetime','end_datetime','no_records']

all_segs['elapsed_time'] = all_segs['end_datetime']-all_segs['start_datetime']
all_segs

# COMMAND ----------

all_segs[all_segs['seg_type']=='st']

# COMMAND ----------

plt.figure(figsize=(40,20))
sns.scatterplot(x='elapsed_time', y='no_records',data=all_segs, hue='seg_type')

# COMMAND ----------

seg_test = '195307S_st14'
test_seg = splt[splt.seg_id==seg_test]
plt.figure(figsize=(20,20))
plt.plot(test_seg['EventDateTimeUTC'], test_seg['distance_from_previous'])

# COMMAND ----------

test_seg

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
# does not mean totally broken

