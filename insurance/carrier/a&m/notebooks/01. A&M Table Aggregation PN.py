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
from functools import reduce

from pyspark.sql.types import IntegerType, StringType, DoubleType, StructType, ArrayType, StructField, BooleanType
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
sns.set()
#plt.rcParams['axes.facecolor'] = 'white'
import warnings
warnings.filterwarnings("ignore")
from pyspark.sql import functions as f
from pyspark.sql.functions import lit, col, udf
#from mlflow import log_metric, log_param, log_artifacts
pd.set_option('max_rows', 200)


pd.set_option('display.max_columns', None)

# COMMAND ----------

# MAGIC %md # Load Time Series Data
# MAGIC 
# MAGIC This is on a new notebook to use a multi-node cluster & leverage spark

# COMMAND ----------

ts_path = 'dbfs:/FileStore/shared_uploads/pnormile@parsyl.com/carrier_sh_st_split_parquet_updt'
alarm_cols = ['AlarmCode0','AlarmCode1','AlarmCode2','AlarmCode3','AlarmCode4','AlarmCode5','AlarmCode6','AlarmCode7']

master_split_spark = (
    spark
    .read
    .parquet(ts_path)
)
for ac in alarm_cols : 
    master_split_spark = master_split_spark.withColumn(ac, col(ac).cast(IntegerType()))
    
master_split_spark = (master_split_spark
                      .sort(['seg_id','EventDateTimeUTC'])
                      .filter((col('Latitude') > 1) & (col('Longitude') < -1))
                     )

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
# MAGIC 
# MAGIC 
# MAGIC Need these fields : TruSerielNumber, DeviceID. These may help calculate chronological age
# MAGIC 
# MAGIC Latitude/Longitude - bin these to locations? 
# MAGIC 
# MAGIC EventDateTimeUTC - Seasons in NA? 

# COMMAND ----------

aggdict = {
    'EventDateTimeUTC' : [[f.min, f.max], ['min_','max_']]
    ,'TRUModelNumber' : [[f.first], ['']]
    ,'TruSerialNumber' : [[f.first], ['']]
    ,'DeviceID' : [[f.first], ['']]
    ,'AssetName' : [[f.first],['']]
    ,'ControlMode' : [[f.first],['']]
    ,'SwitchOnHours' : [[f.min,f.max], ['start_','end_']]
    ,'EngineRunHours' : [[f.min,f.max], ['start_','end_']]
    ,'StandbyHours' : [[f.min,f.max], ['start_','end_']]
    ,'SetpointTemp1' : [[f.first], ['']]
    ,'AmbientTemp' : [[f.mean, f.min, f.max], ['avg_','min_','max_']]
    ,'ReturnAirTemp1' : [[f.mean,f.min,f.max], ['avg_','min_','max_']]
    ,'SupplyAirTemp1' : [[f.mean, f.min, f.max], ['avg_','min_','max_']]
    ,'FuelLevel' : [[f.mean, f.min, f.max], ['avg_','min_','max_']]
    ,'Latitude' : [[f.first, f.last], ['first_','last_']]
    ,'Longitude' : [[f.first, f.last], ['first_','last_']]
    ,'AlarmCode0' : [[f.collect_set], ['']]
    ,'AlarmCode1' : [[f.collect_set], ['']]
    ,'AlarmCode2' : [[f.collect_set], ['']]
    ,'AlarmCode3' : [[f.collect_set], ['']]
    ,'AlarmCode4' : [[f.collect_set], ['']]
    ,'AlarmCode5' : [[f.collect_set], ['']]
    ,'AlarmCode6' : [[f.collect_set], ['']]
    ,'AlarmCode7' : [[f.collect_set], ['']]
    ,'ReadID' : [[f.count], ['count_']]
}

def check_aggdict(aggdict) : 
    """
    check if aggdict has right shape
    doesn't check if types are correct
    """
    
    n = len(aggdict)
    logic_array = np.array([False] * n)
    for i, k in enumerate(aggdict) :
        test0, test1 = False, False
        v = aggdict[k]
        if len(v) == 2 : 
            test0 = True
            if len(v[0]) == len(v[1]) :
                test1 = True
        logic_array[i] = test0 and test1
        
    return logic_array.all()

def spark_agg_df(df, groupby, aggdict) : 
    
    """
    Aggregate a df based on aggdict
    """
    
    assert check_aggdict(aggdict), 'Aggregation dictionary not right'
    
    aggdf = (df
             .groupBy(groupby)
             .agg(
                 *(v[0][i](k).alias(v[1][i] + k) for k,v in aggdict.items() for i in range(len(v[0])))
             )
            )
    
    return aggdf

master_split_agg = spark_agg_df(master_split_spark, ['seg_id','seg_type'], aggdict)

# COMMAND ----------

master_split_agg.count()

# COMMAND ----------

# MAGIC %md 
# MAGIC ### Need to find a way to add alarm duration on here

# COMMAND ----------

master_split_agg.display()

# COMMAND ----------

# MAGIC %md # Add alarm Flags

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
severe_mech_fail_alarms = [
    4,6,15,16,20,30,31,35,51,71,72,100,
    101,102,204,2003,2004,2005,2006,3000,
    3002,5006,5008,5009,5010,5024,5025,
    5026,5027,5028,5030,5031,5032,5033,
    5034,6000,21100,22100,22103,22400,
    22403,22500,22503,22800,22803,23100,
    23101,23800,23803,24100,24103,24200,
    24203,24300,24303,24400,24403,25100,
    25200,25300,25400,25500,25503,25600,
    25603,25800,25803,26100,26105,26106,
    26109,26110,26217,26218,26300,26500,
    27100,29000,29001,29002,29006
]

mech_fail_alarms_array = f.array([lit(x) for x in mech_fail_alarms])
severe_mech_fail_alarms_aray = f.array([lit(x) for x in severe_mech_fail_alarms])

temp_alarms = [53,62,63]

temp_alarms_array = f.array([lit(x) for x in temp_alarms])


logical_or = lambda u, v : (u) | (v) 
alarm_code_fields = ['AlarmCode' + repr(i) for i in range(8)]

def is_alarm(alarm_array, alarm_codes) : 
    set_codes = set(alarm_codes)
    set_alarms = set(alarm_array)
    out = False
    intersect = set_codes.intersection(set_alarms)
    if len(intersect) > 0 :
        out = True
    return out

schema = BooleanType()#StructType([StructField("x1", ArrayType(IntegerType()), False), StructField("y1", ArrayType(IntegerType()), False)])
is_alarm_udf = udf(is_alarm, schema)

def is_any_alarm(alarm_cols, alarm_codes) : 
    log_cols = [is_alarm_udf(col(c), alarm_codes) for c in alarm_cols]
    reduction = reduce(logical_or, log_cols)
    return reduction

master_split_agg = (master_split_agg
                    .withColumn('AlarmCodeMech', is_any_alarm(alarm_code_fields,mech_fail_alarms_array).cast(IntegerType()))
                    .withColumn('AlarmCodeMechSevere', is_any_alarm(alarm_code_fields, severe_mech_fail_alarms_aray).cast(IntegerType()))
                    .withColumn('AlarmCodeTemp', is_any_alarm(alarm_code_fields,temp_alarms_array).cast(IntegerType()))
                    .withColumn('MechTempAlarm', 
                                f.when((col('AlarmCodeMech') == 1) & (col('AlarmCodeTemp') == 1), lit(1)).otherwise(lit(0))
                               )
                    .withColumn('NonMechTempAlarm', 
                                f.when((col('AlarmCodeMech') == 0) & (col('AlarmCodeTemp') == 1), lit(1)).otherwise(lit(0))
                               )
                    .withColumn('SevereMechTempAlarm', 
                                f.when((col('AlarmCodeMechSevere') == 1) & (col('AlarmCodeTemp') == 1), lit(1)).otherwise(lit(0))
                               )
                    .withColumn('FrozenFlag', f.when(col('SetPointTemp1') < 0., lit(1)).otherwise(lit(0)))
                    .withColumn('length_hours', 
                                (f.unix_timestamp('max_EventDateTimeUTC') - f.unix_timestamp('min_EventDateTimeUTC')) / 3600.
                               )
                   )

# COMMAND ----------

(master_split_agg
 .write
 .format('parquet')
 .option('header','true')
 .mode('overwrite')
 .save('dbfs:/FileStore/shared_uploads/pnormile@parsyl.com/carrier_agged_parquet_updt')
)
