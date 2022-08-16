# Databricks notebook source
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter
import seaborn as sns
sns.set()

# COMMAND ----------

def load_asset_data(company_id,cnt_types,accept_null):
    '''
    Loads data for assets for report
    
    kwargs:
    company_id: str, id of company
    cnt_types: list, list of 'type_normalized' asset types to include
    accept_null: bool, True to include null asset types
    '''
    
    if accept_null:
        query = f'''
        select
          dc.device_id,
          dc.container_id,
          cnt.name
        from dev_silver.device_container dc
        join dev_silver.container cnt on cnt.id = dc.container_id
        where
          cnt.company_id = '{company_id}'
          and (cnt.type_normalized in ({str(cnt_types)[1:-1]}) or cnt.type_normalized is null)
        '''
    else:
        query = f'''
        select
          dc.device_id,
          dc.container_id,
          cnt.name
        from dev_silver.device_container dc
        join dev_silver.container cnt on cnt.id = dc.container_id
        where
          cnt.company_id = '{company_id}'
          and cnt.type_normalized in ({str(cnt_types)[1:-1]})
        '''
        
    asset_df = spark.sql(query)
    asset_df = asset_df.toPandas()
    return asset_df

# COMMAND ----------

def load_ts_data(device_ids,start_date_time,stop_date_time):
    '''
    Loads ts data for assets for report
    
    kwargs:
    device_ids: arr, device ids to get data from
    start_date_time: str, earliest dt to get ts from
    stop_date_time: str, latest dt to get ts from
    '''
    
    ts_df = asset_df = spark.sql(f'''
        select
          dtt.device_id, 
          dtt.date_time,
          dtt.temperature
        from dev_silver.device_temp_time dtt 
        where 
          dtt.device_id in ({str(list(device_ids))[1:-1]})
          and dtt.date_time >= '{start_date_time}'
          and dtt.date_time <= '{stop_date_time}'
          and dtt.temperature is not null
        ''')
    
    ts_df = ts_df.toPandas()
    return ts_df

# COMMAND ----------

def gen_report(asset_df,ts_df,temp_upper_band,temp_lower_band,min_readings,gen_visuals):
    '''
    Generates df of quadrant report, optional visuals
    
    kwargs:
    asset_df: df, df of assets to analyze
    ts_df: df, df of associated ts data
    temp_upper_band: int, highest acceptable temp
    temp_lower_band: int, lowest acceptable temp
    min_readings: minimum number of readings to include asset in report
    gen_visuals: bool, generates graphs for analyzed assets
    '''
    
    #label in spec
    ts_df['in_spec'] = np.where((ts_df.temperature <= temp_upper_band) & (ts_df.temperature >= temp_lower_band),1,0)
    
    #eliminate those with insufficient data
    agged = ts_df.groupby('device_id',as_index=False).agg({'date_time':'count'})
    good_ids = agged[agged.date_time >= min_readings].device_id.values
    good_ts = ts_df[ts_df.device_id.isin(good_ids)]
    
    #agg for report
    quad_agged = good_ts.groupby('device_id',as_index=False)\
                        .agg({
                            'in_spec':'mean',
                            'temperature': lambda x:(x.quantile(.9)-x.quantile(.1))
                        })
    
    quad_agged['in_spec_flag'] = np.where(quad_agged.in_spec >= .8,0,1)
    
    quad_agged['vol_flag'] = np.where(quad_agged.temperature >= 4,1,0)
    
    quad_agged = pd.merge(quad_agged,asset_df,on='device_id')
    
    if gen_visuals:
        for device_id in quad_agged.device_id.unique():
            asset_ts = ts_df[ts_df.device_id == device_id][['date_time','temperature']].sort_values('date_time')
            
            fig, ax = plt.subplots(figsize=(12,6))
            sns.lineplot(data=asset_ts,x='date_time',y='temperature')
            date_form = DateFormatter("%b-%d")
            ax.xaxis.set_major_formatter(date_form)
            plt.xticks(fontsize=16,color='grey',fontweight=300)
            plt.yticks(ticks=range(-14,20,4),labels=[str(val)+'°C' for val in range(-14,20,4)],fontsize=16,color='grey')
            plt.ylim(-15,20)
            plt.xlim(asset_ts.set_index('date_time').index[0],asset_ts.set_index('date_time').index[-1])
            plt.xlabel(xlabel='Date',fontsize=16,color='grey')
            plt.ylabel(ylabel='Temperature',fontsize=16,color='grey')
            plt.title(label=quad_agged[quad_agged.device_id == device_id].name.values[0],fontsize=16,color='grey')
            ax.axhspan(ymin=0,ymax=8, facecolor='grey', edgecolor='none', alpha=.2)
            plt.show()
    
    return quad_agged

# COMMAND ----------

def main(company_id,
         cnt_types,
         accept_null,
         start_date_time,
         stop_date_time,
         temp_upper_band,
         temp_lower_band,
         min_readings,
         gen_visuals
        ):
    
    asset_df = load_asset_data(company_id,
                               cnt_types,
                               accept_null)
    ts_df = load_ts_data(device_ids=asset_df.device_id.unique(),
                         start_date_time=start_date_time,
                         stop_date_time=stop_date_time)
    
    quad_agged = gen_report(asset_df,
                            ts_df,
                            temp_upper_band,
                            temp_lower_band,
                            min_readings,
                            gen_visuals)
    
    return quad_agged

# COMMAND ----------


