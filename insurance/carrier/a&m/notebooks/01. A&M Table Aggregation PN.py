# Databricks notebook source
import pandas as pd
#import fastparquet
import numpy as np 
import os
#import mlflow
from collections import defaultdict
#import geopandas as gpd
from shapely.geometry import Point
from pyspark.sql import SQLContext

from pyspark.sql.types import IntegerType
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

# COMMAND ----------

# MAGIC %md # Load Time Series Data
# MAGIC 
# MAGIC This is on a new notebook to use a multi-node cluster & leverage spark

# COMMAND ----------

ts_path = 'dbfs:/FileStore/shared_uploads/pnormile@parsyl.com/carrier_sh_st_split_parquet'
alarm_cols = ['AlarmCode0','AlarmCode1','AlarmCode2','AlarmCode3','AlarmCode4','AlarmCode5','AlarmCode6','AlarmCode7']

master_split_spark = (
    spark
    .read
    .parquet(ts_path)
)
for ac in alarm_cols : 
    master_split_spark = master_split_spark.withColumn(ac, col(ac).cast(IntegerType()))
    
master_split_spark = master_split_spark.sort(['seg_id','EventDateTimeUTC'])

# COMMAND ----------

# MAGIC %md # Transformations & Aggregations to Time Series Data
# MAGIC 
# MAGIC aggdict structure: 
# MAGIC 
# MAGIC &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; keys - field to aggregate by
# MAGIC 
# MAGIC &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; values[0] - list of functions to aggregate
# MAGIC 
# MAGIC &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; values[1] - list of prefixes to add to aggregated field

# COMMAND ----------

aggdict = {
    'EventDateTimeUTC' : [[f.min, f.max], ['min_','max_']],
    'TRUModelNumber' : [[f.first], ['']]
    #continue here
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

}
