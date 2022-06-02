# Databricks notebook source
!pip install stumpy

# COMMAND ----------

import stumpy
import pandas as pd
import numpy as np

# COMMAND ----------

def load_ship_data(ship_ids):
    '''
    Loads shipment data for relevant shipments
    Returns df with shipment ids, device ids, and start times.
    
    kwargs:
    ship_ids: list, array of shipment ideas to label
    '''
    ship_df = spark.sql('''
        select 
            s.id,
            s.start_date_time,
            sd.device_id
        from dev_silver.shipment s
        join dev_silver.shipment_device sd on sd.shipment_id = s.id
        where s.id in ({str(ship_ids)[1:-1]})
    ''')
    ship_df = ship_df.toPandas()
    ship_df['start_date_time'] = pd.to_datetime(ship_df['start_date_time'],yearfirst=True)
    return ship_df.reset_index(drop=True)

def load_ts_data(ship_df):
    '''
    Loads time series data associated with shipments.
    Returns df of shipment time series data.
    
    kwargs:
    ship_df: df, shipment dataframe with col of device_ids
    '''
    ts_df = spark.sql(f'''
     select 
         dtt.device_id,
         dtt.date_time,
         dtt.temperature
     from dev_silver.device_temp_time dtt
     where dtt.device_id in ({str(list(ship_df.device_id.unique()))[1:-1]})
     and dtt.temperature is not null
    ''')
    ts_df = ts_df.toPandas()
    ts_df['date_time'] = pd.to_datetime(ts_df['date_time'],yearfirst=True)
    return ts_df

# COMMAND ----------

def predict_stop_single(start_date_time,
                        device_ts,
                        rolling_readings,
                        delta_thresh,
                        mp_m,
                        mp_l):
    '''
    Takes in single shipment and time series and predicts end time.
    Returns end time (datetime) and method by which it was found (str)

    kwargs:
    start_date_time: datetime, start of shipment
    device_ts: df, time series for shipment
    rolling_readings: int, number of readings to lag in rolling calculations
    delta_thresh: float, min temp change required to label a 'big jump'
    mp_m: int, m param for matrix profile
    mp_l: int, l param for fluss (typically should be same as mp_m)
    '''

    #restrict to just ts after start time
    candidate_ts = device_ts[(device_ts.date_time >= start_date_time)]
    candidate_ts = candidate_ts.sort_values('date_time',ascending=True).reset_index(drop=True)

    #calc rolling change
    candidate_ts['delta'] = candidate_ts.temperature - candidate_ts.temperature.shift(1)
    candidate_ts['rolling_delta'] = candidate_ts.delta.rolling(rolling_readings).mean()
    candidate_ts['big_change_flag'] = np.where(candidate_ts['rolling_delta'] > delta_thresh,1,0)

    #lop off beginning of ts to get rid of starting weirdness
    #the gap of 8 was determined by testing a reasonable range but could be hyperparameters
    candidate_ts_wo_start = candidate_ts.iloc[8:]
    #get indices of big changes
    change_ix = candidate_ts_wo_start[candidate_ts_wo_start['big_change_flag'] != candidate_ts_wo_start['big_change_flag'].shift(1)].index[1:]
    
    #if ts doesn't start close to start time and/or is too short, don't label
    if (len(candidate_ts) < 12):
        pred_stop_time = 'too_short'
        stop_method = 'too_short'
        
    elif candidate_ts.date_time.values[0] < (start_date_time - pd.Timedelta('6 hours')):
        pred_stop_time = 'too_short'
        stop_method = 'too_short'

    #if no real change, give entire ts
    #the windows to lop off were determined by testing a reasonable range but could be hyperparameters
    elif candidate_ts.iloc[12:-12].rolling_delta.max() < 1:
        pred_stop_time = candidate_ts.date_time.values[-1]
        stop_method = 'no_change'

    #if a big jump give start of big jump 
    elif (len(change_ix) > 0): 
        pred_stop_time = candidate_ts.loc[change_ix[0]-rolling_readings].date_time
        stop_method = 'jump'

    #otherwise, matrix profile
    else:
        try:
            m = mp_m
            mp = stumpy.stump(candidate_ts.temperature.values.astype('float64'), m=m)
            L = mp_l
            cac, regime_locations = stumpy.fluss(mp[:, 1], L=L, n_regimes=2, excl_factor=5)
            pred_stop_time = candidate_ts.iloc[regime_locations[0]-3].date_time
            stop_method = 'mp'
        except:
            pred_stop_time = 'mp_fail'
            stop_method = 'mp_fail'

    return pred_stop_time,stop_method

def predict_batch(ship_df,
                  ts_df,
                  rolling_readings,
                  delta_thresh,
                  mp_m,
                  mp_l,
                  verbose=1):
    '''
    Takes in a df of shipments and time series and predicts end time.
    Returns end times (datetime arr) and methods by which they were found (str arr)

    kwargs:
    ship_df: df, df of shipments
    ts_df: df, df of time series
    rolling_readings: int, number of readings to lag in rolling calculations
    delta_thresh: float, min temp change required to label a 'big jump'
    mp_m: int, m param for matrix profile
    mp_l: int, l param for fluss (typically should be same as mp_m)
    verbose: int, 1 updates with progress, 0 does not
    '''

    pred_stop_times = []
    pred_stop_methods = []

    if verbose > 0:
        print('# of shipments:',len(ship_df))
    for n,shipment in ship_df.iterrows():
        if (verbose > 0) & (n%50 == 0):
            print(n,'shipments analyzed')

        pred_stop_time,stop_method = predict_stop_single(start_date_time = shipment.start_date_time,
                                                         device_ts = ts_df[ts_df.device_id == shipment.device_id],
                                                         rolling_readings = rolling_readings,
                                                         delta_thresh = delta_thresh,
                                                         mp_m = mp_m,
                                                         mp_l = mp_l)
        pred_stop_times.append(pred_stop_time)
        pred_stop_methods.append(stop_method)
    
    #convert to unix
    ship_df['pred_stop_time'] = pred_stop_times
    ship_df['pred_stop_time'] = (ship_df['pred_stop_time'] - pd.Timestamp("1970-01-01")) // pd.Timedelta('1s')
    ship_df['pred_stop_method'] = pred_stop_methods
    
    #remove where it breaks/not enough data
    ship_df = ship_df[ship_df.pred_stop_time.apply(lambda x:type(x)) == int]
    
    #agg in case of multiple devices on same shipment
    ship_df = ship_df.groupby('id',as_index=False).pred_stop_time.median()

    return ship_df

# COMMAND ----------

def main(ship_ids,
         rolling_readings=6,
         delta_thresh=1,
         mp_m=10,
         mp_l=10,
         verbose=0):
    '''
    Predicts end times for given set of shipments.
    Returns dataframe of shipment ids and predicted end times.
    
    kwargs:
    ship_ids: list, ids of shipments to analyze
    rolling_readings: int, number of readings to lag in rolling calculations
    delta_thresh: float, min temp change required to label a 'big jump'
    mp_m: int, m param for matrix profile
    mp_l: int, l param for fluss (typically should be same as mp_m) 
    '''
    ship_df = load_ship_data(ship_ids)
    ts_df = load_ts_data(ship_df)
    
    pred_ship_df = predict_batch(ship_df,
                                 ts_df,
                                 rolling_readings=rolling_readings,
                                 delta_thresh=delta_thresh,
                                 mp_m=mp_m,
                                 mp_l=mp_l,
                                 verbose=verbose)
    return pred_ship_df

# COMMAND ----------


