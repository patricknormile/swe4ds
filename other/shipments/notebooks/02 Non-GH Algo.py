# Databricks notebook source
!pip install stumpy

# COMMAND ----------

import pandas as pd
import numpy as np
import stumpy
import matplotlib.pyplot as plt

# COMMAND ----------

# MAGIC %md #Read in data

# COMMAND ----------

mm_labeled_shipments = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/non-gh/labeled_sample_shipments.p')
mm_labeled_shipments = mm_labeled_shipments.reset_index(drop=True)

# COMMAND ----------

be_sz_labeled_shipments = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/non-gh/be_sz_labeled_shipments.p')
be_sz_labeled_shipments = be_sz_labeled_shipments.reset_index(drop=True)

# COMMAND ----------

# mm_labeled_ts = mm_labeled_ts = spark.sql(f'''
#     select 
#         dtt.device_id,
#         dtt.date_time,
#         dtt.temperature
#     from dev_silver.device_temp_time dtt
#     where dtt.device_id in ({str(list(mm_labeled_shipments.device_id.unique()))[1:-1]})
#     and dtt.temperature is not null
# ''')
# mm_labeled_ts = mm_labeled_ts.toPandas()

# be_sz_labeled_ts = spark.sql(f'''
#     select 
#         dtt.device_id,
#         dtt.date_time,
#         dtt.temperature
#     from dev_silver.device_temp_time dtt
#     where dtt.device_id in ({str(list(be_sz_labeled_shipments.device_id.unique()))[1:-1]})
#     and dtt.temperature is not null
# ''')
# be_sz_labeled_ts = be_sz_labeled_ts.toPandas()

# COMMAND ----------

# mm_labeled_ts.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/non-gh/mm_labeled_ts.p')
# be_sz_labeled_ts.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/non-gh/be_sz_labeled_ts.p')

# COMMAND ----------

mm_labeled_ts = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/non-gh/mm_labeled_ts.p')
be_sz_labeled_ts = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/non-gh/be_sz_labeled_ts.p')

# COMMAND ----------

# MAGIC %md Take One (now obsolete, as we want to make it agnostic to the company average shipment length)

# COMMAND ----------

class non_gh_stop_model():
    '''
    An algorithm to take in a set of shipments and their time series and predict the real end times.
    '''
    
    def predict_stop_single(self,
                            start_date_time,
                            cmp_avg_length,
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
        cmp_avg_length: int, average lenghth of shipment for that company in hours
        device_ts: df, time series for shipment
        rolling_readings: int, number of readings to lag in rolling calculations
        delta_thresh: float, min temp change required to label a 'big jump'
        mp_m: int, m param for matrix profile
        mp_l: int, l param for fluss (typically should be same as mp_m)
        '''

        #restrict to 3x normal shipment length
        candidate_ts = device_ts[(device_ts.date_time >= start_date_time) &
                                 (device_ts.date_time <= (start_date_time + pd.Timedelta(10*3*int(cmp_avg_length),'min')))
                                ]
        candidate_ts = candidate_ts.sort_values('date_time',ascending=True).reset_index(drop=True)

        #calc rolling change
        candidate_ts['delta'] = candidate_ts.temperature - candidate_ts.temperature.shift(1)
        candidate_ts['rolling_delta'] = candidate_ts.delta.rolling(rolling_readings).mean()
        candidate_ts['big_change_flag'] = np.where(candidate_ts['rolling_delta'] > delta_thresh,1,0)

        #lop off beginning of ts to get rid of starting weirdness
        candidate_ts_wo_start = candidate_ts.iloc[8:]
        #get indices of big changes
        change_ix = candidate_ts_wo_start[candidate_ts_wo_start['big_change_flag'] != candidate_ts_wo_start['big_change_flag'].shift(1)].index[1:]

        #try except statements below deal with some improperly cleaned data - should be fixed in future
        #if no real change, give entire ts
        if candidate_ts.iloc[12:-12].rolling_delta.max() < 1:
            pred_stop_time = candidate_ts.date_time.values[-1]
            stop_method = 'no_change'

        #if shorter than average, give entire ts
        elif len(candidate_ts) <= cmp_avg_length:
            try:
                pred_stop_time = candidate_ts.date_time.values[-1]
                stop_method = 'short'
            except:
                print(row.device_id)
                pred_stop_time = 'ts_fail'
                stop_method = 'ts_fail'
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

    def predict(self,
                ship_df,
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

            pred_stop_time,stop_method = self.predict_stop_single(start_date_time = shipment.start_date_time,
                                                             cmp_avg_length = shipment.cmp_avg_length,
                                                             device_ts = ts_df[ts_df.device_id == shipment.device_id],
                                                             rolling_readings = rolling_readings,
                                                             delta_thresh = delta_thresh,
                                                             mp_m = mp_m,
                                                             mp_l = mp_l)
            pred_stop_times.append(pred_stop_time)
            pred_stop_methods.append(stop_method)

        return pred_stop_times,pred_stop_methods
    
    def score(self,
              ship_df,
              method,
              thresh = 4):
        '''
        Takes in a df of shipments with true and predicted end times
        Returns proportion of predicted end times within certain period of true end time
        
        kwargs:
        ship_df: df, df of shipments
        method: str, 'sqrt' labels correct if within sqrt of the length of the shipment in hours, 'fixed' within a fixed number of hours
        thresh: int, if using fixed scoring, number of hours of leeway to give
        '''
        
        ship_df['miss_hours'] = (ship_df.pred_stop_time - ship_df.corrected_end_date_time).apply(lambda x:x.total_seconds()/(60*10*6))
            
        if method == 'sqrt':
            ship_df['correct'] = np.where(ship_df.miss_hours.apply(lambda x:np.abs(x)) <= ship_df.length.apply(lambda x:np.sqrt(x.total_seconds()/(60*10*6))),1,0)
        
        elif method == 'fixed':
            ship_df['correct'] = np.where(ship_df.miss_hours.apply(lambda x:np.abs(x)) <= thresh,1,0)
        
        return ship_df['correct'].mean()
            

# COMMAND ----------

from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(mm_labeled_shipments, mm_labeled_shipments['corrected_end_date_time'], test_size=0.33, random_state=42)
# X_train, X_val, y_train, y_val = train_test_split(X_train, y_train, test_size=0.33, random_state=42)

# COMMAND ----------

# MAGIC %md Gridsearch for params

# COMMAND ----------

#takes about an hour to run
from collections import defaultdict

sqrt_score_dict = defaultdict()
fixed_score_dict = defaultdict()
counter = 0
for rolling_readings in [1,2,3,4,6,8]:
    for delta_thresh in [1,1.5,2,3,5]:
        for mp_param in [5,8,10,15,20]:
            if counter%10 == 0:
                print(counter)
            model = non_gh_stop_model(rolling_readings = rolling_readings,
                                      delta_thresh = delta_thresh,
                                      mp_m = mp_param,
                                      mp_l = mp_param,
                                      verbose = 0)
            
            pred_stop_times,pred_stop_methods = model.predict(ship_df = X_train,
                                                              ts_df = mm_labeled_ts)
            X_train['pred_stop_time'] = pred_stop_times
            X_train['pred_stop_method'] = pred_stop_times
            
            sqrt_score_dict[f'rolling_readings:{rolling_readings}, delta_thresh:{delta_thresh}, mp_param:{mp_param}'] = model.score(X_train,'sqrt')
            fixed_score_dict[f'rolling_readings:{rolling_readings}, delta_thresh:{delta_thresh}, mp_param:{mp_param}'] = model.score(X_train,'fixed')
            counter += 1
            

# COMMAND ----------

sqrt_score_df = pd.DataFrame.from_dict(sqrt_score_dict,orient='index',columns=['score'])
sqrt_score_df.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/non-gh/sqrt_score_df.p')
sqrt_score_df[sqrt_score_df.score == sqrt_score_df.score.max()]

# COMMAND ----------

fixed_score_df = pd.DataFrame.from_dict(fixed_score_dict,orient='index',columns=['score'])
fixed_score_df.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/shipments/non-gh/fixed_score_df.p')
fixed_score_df[fixed_score_df.score == fixed_score_df.score.max()]

# COMMAND ----------

tuned_model = non_gh_stop_model()

pred_stop_times,pred_stop_methods = tuned_model.predict(ship_df = X_test,
                                                  ts_df = mm_labeled_ts,
                                                  rolling_readings = 6,
                                                  delta_thresh = 1,
                                                  mp_m = 10,
                                                  mp_l = 10,
                                                  verbose = 1)
test_df = X_test.copy()
X_test['pred_stop_time'] = pred_stop_times
X_test['pred_stop_method'] = pred_stop_times
tuned_model.score(X_test,'sqrt')

# COMMAND ----------

tuned_model.score(X_test,'fixed')

# COMMAND ----------

# MAGIC %md #Take 2: agnostic to company length

# COMMAND ----------

class non_gh_stop_model_agnostic():
    '''
    An algorithm to take in a set of shipments and their time series and predict the real end times.
    '''
    
    def predict_stop_single(self,
                            start_date_time,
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

        #if no real change, give entire ts
        #the windows to lop off were determined by testing a reasonable range but could be hyperparameters
        if candidate_ts.iloc[12:-12].rolling_delta.max() < 1:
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

    def predict(self,
                ship_df,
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

            pred_stop_time,stop_method = self.predict_stop_single(start_date_time = shipment.start_date_time,
                                                             device_ts = ts_df[ts_df.device_id == shipment.device_id],
                                                             rolling_readings = rolling_readings,
                                                             delta_thresh = delta_thresh,
                                                             mp_m = mp_m,
                                                             mp_l = mp_l)
            pred_stop_times.append(pred_stop_time)
            pred_stop_methods.append(stop_method)

        return pred_stop_times,pred_stop_methods
    
    def score(self,
              ship_df,
              method,
              thresh = 4):
        '''
        Takes in a df of shipments with true and predicted end times
        Returns proportion of predicted end times within certain period of true end time
        
        kwargs:
        ship_df: df, df of shipments
        method: str, 'sqrt' labels correct if within sqrt of the length of the shipment in hours, 'fixed' within a fixed number of hours
        thresh: int, if using fixed scoring, number of hours of leeway to give
        '''
        
        ship_df['miss_hours'] = (ship_df.pred_stop_time - ship_df.corrected_end_date_time).apply(lambda x:x.total_seconds()/(60*10*6))
            
        if method == 'sqrt':
            ship_df['correct'] = np.where(ship_df.miss_hours.apply(lambda x:np.abs(x)) <= ship_df.length.apply(lambda x:np.sqrt(x.total_seconds()/(60*10*6))),1,0)
        
        elif method == 'fixed':
            ship_df['correct'] = np.where(ship_df.miss_hours.apply(lambda x:np.abs(x)) <= thresh,1,0)
        
        return ship_df['correct'].mean()

# COMMAND ----------

agnostic_model = non_gh_stop_model_agnostic()
pred_stop_times,pred_stop_methods = agnostic_model.predict(ship_df = X_train.reset_index(),
                                                  ts_df = mm_labeled_ts,
                                                  rolling_readings = 6,
                                                  delta_thresh = 1,
                                                  mp_m = 10,
                                                  mp_l = 10,
                                                  verbose = 1)
ag_test_df = X_train.copy()
ag_test_df['pred_stop_time'] = pred_stop_times
ag_test_df['pred_stop_method'] = pred_stop_methods
agnostic_model.score(ag_test_df,'sqrt')

# COMMAND ----------

agnostic_model.score(ag_test_df,'fixed',thresh=2)

# COMMAND ----------

agnostic_model.score(ag_test_df,'fixed',thresh=4)

# COMMAND ----------

# MAGIC %md # Generating some plots for doc

# COMMAND ----------

ag_test_df[(ag_test_df.correct == 1) & (ag_test_df.pred_stop_method == 'jump')].sample(5)

# COMMAND ----------

def plot_pred_shipment(ship_df,ts_df,idx,corrected_flag=True):
    print(ship_df.loc[idx])
    curr_ts = ts_df[ts_df.device_id == ship_df.loc[idx].device_id]
    curr_ts = curr_ts[(curr_ts.date_time <= (ship_df.loc[idx].start_date_time + pd.Timedelta(10*3*int(ship_df.loc[idx].cmp_avg_length),'min')))]
    curr_ts = curr_ts.sort_values('date_time').set_index('date_time')

    fig, ax = plt.subplots(figsize=(8,4))
    curr_ts.temperature.plot()
    plt.axvline(x=ship_df.loc[idx].start_date_time,
                color='g')
    if (ship_df.loc[idx].end_date_time != None) & (corrected_flag==True):
        plt.axvline(x=ship_df.loc[idx].corrected_end_date_time,
                    color='r')
    elif (ship_df.loc[idx].end_date_time != None) & (corrected_flag==False):
        plt.axvline(x=ship_df.loc[idx].end_date_time,
                    color='r')
    plt.axvline(x=ship_df.loc[idx].pred_stop_time,
                color='b')
    plt.ylabel(ylabel='temp (c)')
    plt.show()

# COMMAND ----------

plot_pred_shipment(ship_df=ag_test_df,ts_df=mm_labeled_ts,idx=256)

# COMMAND ----------

# MAGIC %md #Now let's try it on the Brian and Sam labeled shipments
# MAGIC Does worse, but largely because I think there are some errors in their labeling

# COMMAND ----------

agnostic_model = non_gh_stop_model_agnostic()
pred_stop_times,pred_stop_methods = agnostic_model.predict(ship_df = be_sz_labeled_shipments.reset_index(),
                                                  ts_df = be_sz_labeled_ts,
                                                  rolling_readings = 6,
                                                  delta_thresh = 1,
                                                  mp_m = 10,
                                                  mp_l = 10,
                                                  verbose = 1)
be_sz_test_df = be_sz_labeled_shipments.copy()
be_sz_test_df['pred_stop_time'] = pred_stop_times
be_sz_test_df['pred_stop_method'] = pred_stop_methods
#can't score given that they don't have corrected end times col

# COMMAND ----------

be_sz_test_df = be_sz_test_df[be_sz_test_df.pred_stop_time.apply(lambda x:type(x)) == pd._libs.tslibs.timestamps.Timestamp]
be_sz_test_df['pred_stop_time'] = pd.to_datetime(be_sz_test_df['pred_stop_time'],yearfirst=True)
be_sz_test_df['correct'] = np.where(np.abs((be_sz_test_df.pred_stop_time - be_sz_test_df.end_date_time).apply(lambda x:x.total_seconds()/(60*10*6))) < 4,1,0)

# COMMAND ----------

be_sz_test_df.correct.mean()

# COMMAND ----------

# MAGIC %md It does very poorly on these, but spot checking it think it's because they hand labels either weren't entered correctly or were wrong

# COMMAND ----------

be_sz_test_df[be_sz_test_df.correct == 0].head(10)

# COMMAND ----------

plot_pred_shipment(ship_df=be_sz_test_df,ts_df=be_sz_labeled_ts,idx=4,corrected_flag=False)

# COMMAND ----------


