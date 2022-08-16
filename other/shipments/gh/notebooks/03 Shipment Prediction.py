# Databricks notebook source
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# COMMAND ----------

def load_ship_data(company_ids):
    '''
    Loads in shipment data for specified companies
    
    kwargs: 
    company_id: str, companies to process
    '''
    
    query = f'''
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
        where s.company_id in ({str(company_ids)[1:-1]})
    '''
    gh_ship_df = spark.sql(query)
    gh_ship_df = gh_ship_df.toPandas()
    
    return gh_ship_df

def load_dc_mapping():
    '''
    Load in device container mapping data
    '''
    
    query = '''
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
    '''
    dc_mapping = spark.sql(query)
    dc_mapping = dc_mapping.toPandas()
    
    return dc_mapping

def load_ts_data(device_ids):
    '''
    Load in ts data for specified devices
    
    kwargs:
    device_ids: list, list of device ids on said shipments
    '''
    query = f'''
        select 
            dtt.device_id,
            dtt.date_time,
            dtt.temperature
        from dev_silver.device_temp_time dtt
        where dtt.device_id in ({str(device_ids)[1:-1]})
        and dtt.temperature is not null
    '''
    
    gh_ts_df = spark.sql(query)
    gh_ts_df = gh_ts_df.toPandas()
    
    return gh_ts_df
    


# COMMAND ----------

def initial_trim(gh_ship_df,dc_mapping):
    '''
    Performs initial trim of shipments based off test data and container associations
    
    kwargs:
    gh_ship_df: df, df of shipments
    dc_mapping: df, df of device container mappings
    '''
    
    #remove test devices
    gh_ship_df = gh_ship_df[(~gh_ship_df.name.astype('str').str.lower().str.match('.*test.*')) &
                            (~gh_ship_df.description.astype('str').str.lower().str.match('.*test.*')) & 
                            (~gh_ship_df.goods.astype('str').str.lower().str.match('.*test.*'))]
    
    #associated devices with containers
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
            
    #cut bad containers
    gh_ship_df = gh_ship_df[gh_ship_df.type_normalized.isin(['carrier','coldbox','no_assc','standard'])]
    
    return gh_ship_df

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
            ship_ts[ship_ts.date_time <= ship_ts.date_time.values[0] + pd.Timedelta(18,'hours')]
            ship_ts = ship_ts.sort_values('date_time').reset_index(drop=True)
        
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
    ship_ts = ship_ts.drop_duplicates(subset='date_time').reset_index(drop=True)
        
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

def main(company_ids,rolling_readings=3,delta_thresh=1,verbose=0):
    '''
    Loads data, trims, and cleans up end times for shipments
    
    kwargs:
    company_ids: list, list of ids of companies whose shipments we are cleaning
    rolling_readings: int, # of readings to use to calculate changes
    delta_thresh: int, min size of jump to call a 'big' jump
    verbose: int, updates on progress if > 0
    '''
    
    gh_ship_df = load_ship_data(company_ids)
    if verbose>0:
        print('got shipments')
    dc_mapping = load_dc_mapping()
    gh_ts_df = load_ts_data(device_ids=list(gh_ship_df.device_id.unique()))
    if verbose>0:
        print('got ts')
    
    gh_ship_df = initial_trim(gh_ship_df,dc_mapping)
    if verbose>0:
        print('initial trim done')
    
    gh_ship_df = process_batch(gh_ship_df,gh_ts_df,rolling_readings,delta_thresh,verbose)
    
    return gh_ship_df[['id','valid','corrected_stop_time']]

# COMMAND ----------

master_result = main(['86cd7b58-b47a-11e8-bede-8fee55bd2cbe', '819a5bb0-b47a-11e8-bed9-a7787a7e5890', '7f175fdc-b47a-11e8-bed1-778dc990527b'],
                      verbose=1)

# COMMAND ----------

#check that the numbers make sense
master_result.valid.value_counts()

# COMMAND ----------

#save to bronze table
spark.createDataFrame(master_result).write.saveAsTable("prod_bronze.gh_shipments_real")

# COMMAND ----------


