# Databricks notebook source
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# COMMAND ----------

trimmed_shipments = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/gh/trimmed_shipments.p')
ts_df = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/gh/shipment_ts.p')

# COMMAND ----------

def plot_shipment(ts_df,row,n_days):
    '''
    Helper function to plot shipments and their time series
    '''
    
    print(row[['company_name','start_date_time','end_date_time','type_normalized','length']])
    print(row['name'])
    curr_ts = ts_df[ts_df.device_id == row.device_id]
    curr_ts = curr_ts[(curr_ts.date_time >= (row.start_date_time - pd.Timedelta(2*60,'min'))) & 
                      (curr_ts.date_time <= (row.start_date_time + pd.Timedelta(24*60*n_days,'min')))]
    curr_ts = curr_ts.sort_values('date_time').set_index('date_time')
    
    fig, ax = plt.subplots(figsize=(8,4))
    curr_ts.temperature.plot()
    plt.axvline(x=row.start_date_time,
                color='g')
    if row.end_date_time <= (row.start_date_time + pd.Timedelta(24*60*3,'min')):
        plt.axvline(x=row.end_date_time,
                    color='r')
    plt.show()

# COMMAND ----------

def calc_end_time(ship_ts,rolling_readings=3,delta_thresh=1):
    '''
    Calculates the end time for 'good' shipments
    
    kwargs:
    ship_ts: df, dataframe of shipment time series
    rolling_readings: int, # of readings to use to calculate changes
    delta_thresh: int, min size of jump to call a 'big' jump
    '''
    
    #calc rolling change
    ship_ts['delta'] = ship_ts.temperature - ship_ts.temperature.shift(1)
    ship_ts['rolling_delta'] = ship_ts.delta.rolling(rolling_readings).mean()
    ship_ts['big_change_flag'] = np.where(ship_ts['rolling_delta'] > delta_thresh,1,0)

    #lop off beginning of ts to get rid of starting weirdness
    #the gap of 8 was determined by testing a reasonable range but could be hyperparameters
    ship_ts_wo_start = ship_ts.iloc[12:]
    #get indices of big changes
    change_ix = ship_ts_wo_start[ship_ts_wo_start['big_change_flag'] != ship_ts_wo_start['big_change_flag'].shift(1)].index[1:]
    
    #if there's no big change, give whole ts
    if ship_ts.iloc[6:-6].rolling_delta.max() < 1:
        valid = True
        corrected_stop_time = ship_ts.date_time.values[-1]
    
    #if a big jump, give start of big jump
    elif (len(change_ix) > 0): 
        valid = True
        corrected_stop_time = ship_ts.loc[change_ix[0]-rolling_readings].date_time
        
    #if no big jump give entire ts
    else:
        valid = True
        corrected_stop_time = ship_ts.date_time.values[-1]
    
    return valid,corrected_stop_time


# COMMAND ----------

def process_shipment_single(start_date_time,end_date_time,device_ts,rolling_readings=3,delta_thresh=1):
    '''
    Determines whether a shipment is a real one, and if so calculates an end time
    
    kwargs:
    start_date_time: dt, start of shipment
    end_date_time: dt, end of shipment, if it exists
    device_ts: df, df of ts data for the device on the shipment
    rolling_readings: int, # of readings to use to calculate changes
    delta_thresh: int, min size of jump to call a 'big' jump
    '''
    
    #get ts data
    if pd.notnull(end_date_time):
        ship_ts = device_ts[(device_ts.date_time >= start_date_time) & (device_ts.date_time <= end_date_time)]
        #give hard cap of 18 hours of data
        if len(ship_ts) > 0:
            ship_ts = ship_ts.sort_values('date_time').reset_index(drop=True)
            ship_ts = ship_ts[ship_ts.date_time <= (ship_ts.date_time.values[0] + pd.Timedelta(18,'hours'))]
        
    else:
        #grab two days
        ship_ts = device_ts[(device_ts.date_time >= start_date_time) & (device_ts.date_time <= (start_date_time + pd.Timedelta(36,'hours')))]
        ship_ts = ship_ts.sort_values('date_time').reset_index(drop=True)
        #find gaps
        ship_ts['lag'] = ship_ts.date_time-ship_ts.date_time.shift(1)
        change_ix = ship_ts[ship_ts.lag > pd.Timedelta(15,'min')].index
        #if a gap, grab first cluster
        if len(change_ix) > 0:
            ship_ts = ship_ts.loc[:change_ix[0]-1]
        
        #hard cap of 18 hours
        if len(ship_ts) > 0:
            ship_ts[ship_ts.date_time <= (ship_ts.date_time.values[0] + pd.Timedelta(18,'hours'))]
        ship_ts = ship_ts.reset_index(drop=True)
    ship_ts = ship_ts.drop_duplicates(subset='date_time')
    print(ship_ts)
        
    #grab a potentially longer portion of ts to confirm it's not in a fridge
    long_ship_ts = device_ts[(device_ts.date_time >= start_date_time) & (device_ts.date_time <= (start_date_time + pd.Timedelta(168,'hours')))]
    long_ship_ts = long_ship_ts.sort_values('date_time')
    #find gaps
    long_ship_ts['lag'] = long_ship_ts.date_time-long_ship_ts.date_time.shift(1)
    change_ix = long_ship_ts[long_ship_ts.lag > pd.Timedelta(15,'min')].index
    #if a gap, grab first cluster
    if len(change_ix) > 0:
        long_ship_ts = long_ship_ts.loc[:change_ix[0]]
    long_ship_ts = long_ship_ts.reset_index(drop=True)
    long_ship_ts = long_ship_ts.drop_duplicates(subset='date_time')
    
    #if there's no/not enough ts data, throw it out
    if len(ship_ts) <= 6:
        valid = False
        corrected_stop_time = pd.NaT
        reason = 'too short'
    
    #if it's out of range, throw it out
    #exclude first half hour for pull down
    elif ((ship_ts.iloc[3:].temperature.median() > 12)):
        valid = False
        corrected_stop_time = pd.NaT
        reason = 'out of range'
        
    #last check to see if it's secretly in a fridge
    elif (len(long_ship_ts) > 144):
        valid = False
        corrected_stop_time = pd.NaT
        reason = 'too long'
    
    #if it's good, find the end time
    else: 
        valid,corrected_stop_time = calc_end_time(ship_ts=ship_ts,rolling_readings=rolling_readings,delta_thresh=delta_thresh)
        reason = 'good'
    
    return valid,corrected_stop_time,reason
        
    

# COMMAND ----------

def process_batch(ship_df,ts_df,rolling_readings=3,delta_thresh=1,verbose=0):
    '''
    Label batch of shipments
    
    kwargs:
    ship_df: df, df of shipment to label
    ts_df: df, df of all temp data associated with devices on those shipments
    rolling_readings: int, # of readings to use to calculate changes
    delta_thresh: int, min size of jump to call a 'big' jump
    verbose: int, updates on progress if > 0
    '''
    
    if verbose > 0:
        print('n shipments:',len(ship_df))
    for idx,row in ship_df.iterrows():
        device_ts = ts_df[ts_df.device_id == row.device_id]
        if (verbose > 0) & (idx%10 == 0):
            print(idx)
        valid,corrected_stop_time,reason = process_shipment_single(row.start_date_time,
                                                                    row.end_date_time,
                                                                    device_ts,
                                                                    rolling_readings,
                                                                    delta_thresh)
        ship_df.loc[idx,'valid'] = valid
        ship_df.loc[idx,'corrected_stop_time'] = corrected_stop_time
        ship_df.loc[idx,'reason'] = reason
            
    return ship_df

# COMMAND ----------

# MAGIC %md #Label dataset

# COMMAND ----------

labeled_shipments = trimmed_shipments.sample(300,random_state=42)
labeled_shipments = labeled_shipments.reset_index(drop=True)

# COMMAND ----------

# MAGIC %md Here I went through each shipment in that sample and labeled whether or not it appeared to be a 'real' shipment. Factors considered were:
# MAGIC - Length and continuity of TS data
# MAGIC - Temperature range
# MAGIC - Company
# MAGIC - Shape of TS data

# COMMAND ----------

plot_shipment(ts_df=ts_df,row=labeled_shipments.loc[299],n_days=3)    

# COMMAND ----------

valid_labels2 = [
    1,0,1,1,0,1,1,1,0,1, 0,0,1,0,0,0,0,0,1,1, 1,1,1,0,1,0,0,1,1,1, 1,1,0,0,0,0,1,0,0,1, 1,0,1,1,1,0,0,0,0,1,
    0,1,1,0,0,0,1,0,0,0, 0,0,1,1,0,0,0,1,0,1, 0,0,1,0,0,0,0,0,0,0, 1,0,0,1,1,0,0,0,0,0, 0,0,0,0,0,0,0,0,1,0
]

valid_labels1 = [
    0,0,0,1,1,0,0,0,0,1, 1,0,1,0,1,0,0,0,1,0, 1,0,1,0,0,1,0,0,0,0, 1,1,1,1,1,0,0,1,1,1, 1,0,0,0,1,0,1,0,1,0,
    0,0,0,1,0,1,0,1,1,1, 1,0,0,0,1,1,0,1,0,1, 0,0,1,0,0,0,0,0,0,1, 0,1,1,0,0,0,0,1,1,0, 1,0,0,1,1,1,0,0,0,1
]

valid_labels0 = [
    0,0,0,0,1,1,0,0,0,0, 1,0,1,0,0,0,1,1,0,0, 0,0,0,1,0,0,1,0,1,1, 1,1,0,1,0,0,1,1,1,1, 0,1,1,1,0,0,0,1,0,0,
    0,0,0,1,0,0,0,0,1,1, 0,0,1,1,0,1,1,1,0,0, 0,1,1,1,1,0,1,1,0,0, 0,1,1,0,0,0,0,0,1,0, 0,0,0,1,0,1,0,0,1,1,
]
valid_labels = valid_labels0+valid_labels1+valid_labels2

# COMMAND ----------

len(valid_labels)

# COMMAND ----------

labeled_shipments['true'] = valid_labels

# COMMAND ----------

# labeled_shipments.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/gh/labeled_true_shipment.p')

# COMMAND ----------

labeled_shipments = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/gh/labeled_true_shipment.p')

# COMMAND ----------

# MAGIC %md # Test time!

# COMMAND ----------

#takes about ten minutes; result also saved and can be loaded below
labeled_shipments = process_batch(ship_df=labeled_shipments,ts_df=ts_df,rolling_readings=3,delta_thresh=1,verbose=1)

# COMMAND ----------

# labeled_shipments.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/gh/labeled_true_pred_shipment.p')
labeled_shipments = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/gh/labeled_true_pred_shipment.p')

# COMMAND ----------

labeled_shipments[labeled_shipments.company_name == 'Ethiopia FiT']

# COMMAND ----------

plot_shipment(ts_df=ts_df,row=labeled_shipments.loc[57],n_days=7)    

# COMMAND ----------

process_shipment_single(labeled_shipments.loc[57].start_date_time,
                        labeled_shipments.loc[57].end_date_time,
                        ts_df[ts_df.device_id == labeled_shipments.loc[57].device_id],
                        rolling_readings=3,delta_thresh=1)

# COMMAND ----------

labeled_shipments.valid.value_counts()

# COMMAND ----------

labeled_shipments.true.value_counts()

# COMMAND ----------

labeled_shipments['correct'] = labeled_shipments.true == labeled_shipments.valid

# COMMAND ----------

labeled_shipments.correct.mean()

# COMMAND ----------

#accuracy by company
labeled_shipments.groupby('company_name',as_index=False).agg({
    'id':'count','correct':'mean'
}).sort_values('id',ascending=False)

# COMMAND ----------

#precision by company
labeled_shipments[labeled_shipments.valid == True].groupby('company_name',as_index=False).agg({
    'id':'count','correct':'mean'
}).sort_values('id',ascending=False)

# COMMAND ----------

#recall by company
labeled_shipments[labeled_shipments.true == True].groupby('company_name',as_index=False).agg({
    'id':'count','correct':'mean'
}).sort_values('id',ascending=False)

# COMMAND ----------

# MAGIC %md Looking at misses and making plots for doc

# COMMAND ----------

labeled_shipments[(labeled_shipments.correct == False)].reason.value_counts()

# COMMAND ----------

plot_shipment(ts_df=ts_df,row=labeled_shipments.loc[4],n_days=7)    

# COMMAND ----------

from sklearn.metrics import precision_score,recall_score

# COMMAND ----------

precision_score(labeled_shipments.true,
                np.where(labeled_shipments.valid,1,0))

# COMMAND ----------

recall_score(labeled_shipments.true,
             np.where(labeled_shipments.valid,1,0))
