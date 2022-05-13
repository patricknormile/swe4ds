# Databricks notebook source
# MAGIC %pip install geopandas

# COMMAND ----------

# MAGIC %pip install fastparquet

# COMMAND ----------

# MAGIC %md # Run on Single Node Large due to pandas operations

# COMMAND ----------

#note: if running with the entire ts, run on single-node-large cluster. else, can run on smaller cluster

import pandas as pd
import fastparquet
import numpy as np 
import os
import mlflow
from collections import defaultdict
import geopandas as gpd
from shapely.geometry import Point
from pyspark.sql import SQLContext
from sklearn.cluster import DBSCAN
import matplotlib
import seaborn as sns
sns.set()
#plt.rcParams['axes.facecolor'] = 'white'
import warnings
warnings.filterwarnings("ignore")
from pyspark.sql import functions as f
from pyspark.sql.functions import lit, col
from mlflow import log_metric, log_param, log_artifacts
pd.set_option('max_rows', 200)


pd.set_option('display.max_columns', None)

#controls for re-creating vs loading previously computed dataframes
recreate_ts = False
recreate_distance = False
recreate_master = True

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
    ts.to_parquet('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_split_alarm_ts_parquet')

else : 
    if recreate_distance : 
        ts = pd.read_parquet('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_split_alarm_ts_parquet')
    else :
        print("Time series not needed so not created")
try : 

    ts_rows, ts_cols = ts.shape    
    print(f"Time series data loaded with {ts_rows} rows and {ts_cols} columns")
except : 
    pass

# COMMAND ----------

# MAGIC %md # Add distance

# COMMAND ----------

if recreate_distance : 
    master = pd.DataFrame()
    unq_asset = ts.AssetName.unique()
    print(len(unq_asset))
    for n,asset_name in enumerate(unq_asset):
        if n%20==0:
            print(n)
        #get ts for one asset
        sub = ts[ts.AssetName == asset_name]
        #remove weird case where reefer resets
        sub = sub[(sub.Latitude > 1) & (sub.Longitude < -1)]
        sub = sub.sort_values('EventDateTimeUTC').reset_index(drop=True)
        #get point to point distances
        gdf = gpd.GeoDataFrame(geometry=gpd.points_from_xy(sub.Longitude, sub.Latitude),
                               crs="EPSG:4326").to_crs("EPSG:2163")
        sub['distance_from_previous'] = gdf.distance(gdf.shift(1))

        master = pd.concat([master,sub])

    #save it
    master.to_parquet('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_split_alarm_ts_distance_parquet')
else : 
    master = pd.read_parquet('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_split_alarm_ts_distance_parquet')

master_nrow, master_ncol = master.shape
print(f"Distance df created with {master_nrow} rows & {master_ncol} columns")

# COMMAND ----------

###########################################################################
###########################################################################
###########################################################################
################################# DELETE ##################################
###########################################################################
###########################################################################
###########################################################################

dbscan_eps = 2
dbscan_minpts = 4
min_shipment_length = '0 days 2:05:00'
min_storage_length = '0 days 2:05:00'
min_excursion_pts = 5
distance_param=3000

split_df = pd.DataFrame()
asset_ex = '124815HR'#'195389R'
asset_df = master[master.AssetName==asset_ex]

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
        dfs = []
        def split_df_by_setpoint(df) : 
            global dfs
            df = df.sort_values('EventDateTimeUTC')
            sp0 = df['SetpointTemp1'].values[0]
            dfcand = df[df['SetpointTemp1'] != sp0]
            if len(dfcand) == 0 : 
                dfs.append(df)
            else : 
                lowest_ind = dfcand.index[0]
                dfs.append(df.loc[:lowest_ind])
                split_df_by_setpoint(df.loc[lowest_ind:])
            return dfs

        clust_df = asset_df[asset_df['cluster_label'] == cn].sort_values('EventDateTimeUTC')
        
        split_dfs = split_df_by_setpoint(clust_df)
        
        for subdf in split_dfs : 
        
            mintime, maxtime = np.min(subdf['EventDateTimeUTC']), np.max(subdf['EventDateTimeUTC'])
            max_movement = subdf['distance_from_previous'].max()

            if len(subdf) > min_excursion_pts : 

                if (
                    (maxtime - mintime) > pd.Timedelta(min_shipment_length) 
                    and max_movement > distance_param # find a better way to do this
                ) : 
                    segtype = 'sh'
                    subdf['seg_id'] = '_'.join([asset_ex, segtype, repr(ship_counter)])
                    subdf['seg_type'] = segtype
                    ship_counter += 1

                elif (
                    (maxtime - mintime) > pd.Timedelta(min_storage_length) 
                    and max_movement <= distance_param
                ) :
                    segtype = 'st'
                    subdf['seg_id'] = '_'.join([asset_ex, segtype, repr(ship_counter)])
                    subdf['seg_type'] = segtype
                    stor_counter += 1

                else : 
                    segtype = 'uk'
                    subdf['seg_id'] = '_'.join([asset_ex, segtype, repr(ship_counter)])
                    subdf['seg_type'] = segtype
                    uk_counter += 1

                split_df = pd.concat([split_df, subdf])
            
print(ship_counter, stor_counter, uk_counter)    

# COMMAND ----------

nonoutlier_cluster_labels

# COMMAND ----------


def split_asset_df_kde(asset,
                       asset_df,
                       dbscan_eps,
                       dbscan_minpts, 
                       min_shipment_length, 
                       min_storage_length, 
                       min_excursion_pts,
                       distance_param=3000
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
                # recursive function to split cluster by set point temps
                dfs = []
                def split_df_by_setpoint(df) : 
                    #global dfs
                    df = df.sort_values('EventDateTimeUTC')
                    sp0 = df['SetpointTemp1'].values[0]
                    dfcand = df[df['SetpointTemp1'] != sp0]
                    if len(dfcand) == 0 : 
                        dfs.append(df)
                    else : 
                        lowest_ind = dfcand.index[0]
                        dfs.append(df.loc[:lowest_ind])
                        split_df_by_setpoint(df.loc[lowest_ind:])
                    return dfs

                clust_df = asset_df[asset_df['cluster_label'] == cn].sort_values('EventDateTimeUTC')

                split_dfs = split_df_by_setpoint(clust_df)

                for subdf in split_dfs : 

                    #subdf = asset_df[asset_df['cluster_label'] == cn]
                    mintime, maxtime = np.min(subdf['EventDateTimeUTC']), np.max(subdf['EventDateTimeUTC'])
                    max_movement = np.clip(subdf['distance_from_previous'], 0, 9999999).max()

                    if len(subdf) > min_excursion_pts : 

                        if (
                            (maxtime - mintime) > pd.Timedelta(min_shipment_length) 
                            and max_movement > distance_param 
                        ) : 
                            segtype = 'sh'
                            subdf['seg_id'] = '_'.join([asset, segtype, repr(ship_counter)])
                            subdf['seg_type'] = segtype
                            ship_counter += 1

                        elif (
                            (maxtime - mintime) > pd.Timedelta(min_storage_length) 
                            and max_movement <= distance_param
                        ) :
                            segtype = 'st'
                            subdf['seg_id'] = '_'.join([asset, segtype, repr(stor_counter)])
                            subdf['seg_type'] = segtype
                            stor_counter += 1

                        else : 
                            segtype = 'uk'
                            subdf['seg_id'] = '_'.join([asset, segtype, repr(uk_counter)])
                            subdf['seg_type'] = segtype
                            uk_counter += 1
                            

                        split_df = pd.concat([split_df, subdf])
                del dfs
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
    master = []
    unq_assets = df.AssetName.unique()
    print(len(unq_assets))
    for i,asset in enumerate(unq_assets):
        if i % 20 == 0 : 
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
        master.append(shipment_asset_df)
        del asset_df
    master_out = pd.concat(master, axis=0)
    return master_out

# COMMAND ----------

if recreate_master :     
    #now split all the time series (again, takes about 3 hours)
    master_split = split_whole_kde_df(master
                                      ,dbscan_eps = 4
                                      , dbscan_minpts = 4
                                      , min_shipment_length = '0 days 2:05:00'
                                      , min_storage_length = '0 days 2:05:00'
                                      , min_excursion_pts = 5
                                      , distance_param=3000)
    
    #save it
    master_split['lag'] = master_split['lag'] / np.timedelta64(1, 's')
    master_split.to_parquet('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_sh_st_split_parquet_updt')
    
else : 
    #master = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_split_alarm_ts_distance.p')
    master_split = pd.read_parquet('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_sh_st_split_parquet')
    
ms_rows, ms_cols = master_split.shape
print(f"Master split data frame loaded with {ms_rows} rows and {ms_cols} columns")
