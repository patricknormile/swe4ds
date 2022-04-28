# Databricks notebook source
# MAGIC %pip install geopandas

# COMMAND ----------

import pandas as pd
import numpy as np 
import os
import geopandas as gpd
from collections import defaultdict
from shapely.geometry import Point
from pyspark.sql import SQLContext
from functools import reduce

from pyspark.sql.types import IntegerType, StringType, DoubleType, StructType, ArrayType, StructField, BooleanType
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
sns.set()
import warnings
warnings.filterwarnings("ignore")
from pyspark.sql import functions as f
from pyspark.sql.functions import lit, col, udf
pd.set_option('max_rows', 200)


pd.set_option('display.max_columns', None)

# COMMAND ----------

# MAGIC %md # Load in Matt's Agged DF

# COMMAND ----------

ship_agged = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_ship_agged.p')
stor_agged = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_stor_agged.p')

ship_agged['ship_flag'] = 1
stor_agged['ship_flag'] = 0

matt_dataframe = pd.concat([ship_agged, stor_agged])
matt_dataframe['frozen_flag'] = np.where(matt_dataframe.SetpointTemp1 < 0, 1, 0)
matt_dataframe_orig = matt_dataframe.copy()

# COMMAND ----------

# MAGIC %md #Load in my Dataframe

# COMMAND ----------

pat_dataframe = spark.read.parquet('dbfs:/FileStore/shared_uploads/pnormile@parsyl.com/carrier_agged_parquet').toPandas()
pat_dataframe = pat_dataframe[pat_dataframe['seg_type']!= 'uk']
pat_dataframe['ship_flag'] = np.where(pat_dataframe['seg_type']=='sh', 1, 0)
pat_dataframe_orig = pat_dataframe.copy()

# COMMAND ----------

matt_dataframe.describe()

# COMMAND ----------

pat_dataframe.describe()

# COMMAND ----------

# MAGIC %md # Remove outliers based on time

# COMMAND ----------

matt_dataframe = matt_dataframe[matt_dataframe['length'] > '0 days 05:00:00']
pat_dataframe = pat_dataframe[(pat_dataframe['length_hours'] >= 3) & (pat_dataframe['length_hours'] < 50*24)]

# COMMAND ----------

matt_dataframe.describe()

# COMMAND ----------

pat_dataframe.describe()

# COMMAND ----------

gdf1 = gpd.GeoDataFrame(geometry=gpd.points_from_xy(pat_dataframe['last_Longitude'], pat_dataframe['last_Latitude']),
                               crs="EPSG:4326").to_crs("EPSG:2163")
gdf0 = gpd.GeoDataFrame(geometry=gpd.points_from_xy(pat_dataframe['first_Longitude'], pat_dataframe['first_Latitude']),
                               crs="EPSG:4326").to_crs("EPSG:2163")
dist = gdf1.distance(gdf0)
pat_dataframe['net_distance'] = dist

# COMMAND ----------

pat_dataframe[pat_dataframe.seg_type=='st'].net_distance.hist()

# COMMAND ----------

gdf1 = gpd.GeoDataFrame(geometry=gpd.points_from_xy(matt_dataframe['Longitude_stop'], matt_dataframe['Latitude_stop']),
                               crs="EPSG:4326").to_crs("EPSG:2163")
gdf0 = gpd.GeoDataFrame(geometry=gpd.points_from_xy(matt_dataframe['Longitude_start'], matt_dataframe['Latitude_start']),
                               crs="EPSG:4326").to_crs("EPSG:2163")
dist = gdf1.distance(gdf0)
matt_dataframe['net_distance'] = dist

# COMMAND ----------

matt_dataframe[matt_dataframe.ship_flag==0].net_distance.hist()

# COMMAND ----------

pat_dataframe.display()

# COMMAND ----------

BBox = (pat_dataframe.last_Longitude.min(),   pat_dataframe.last_Longitude.max(),  pat_dataframe.last_Latitude.min(), pat_dataframe.last_Latitude.max())
BBox

# COMMAND ----------


plt.scatter(pat_dataframe.last_Longitude, pat_dataframe.last_Latitude)
plt.show()

# COMMAND ----------

df = pat_dataframe[(pat_dataframe.last_Longitude < -1) & (pat_dataframe.last_Latitude > 1)][['last_Longitude','last_Latitude','first_Longitude','first_Latitude']]
plt.scatter(df.last_Longitude, df.last_Latitude)
plt.show()

# COMMAND ----------

plt.scatter(df.first_Longitude, df.first_Latitude)
plt.show()

# COMMAND ----------

# MAGIC %md # Pricing Matrix - Descriptive Stats
# MAGIC 
# MAGIC 
# MAGIC Descriptive stats for mechanical age (control for shipment length) & model 

# COMMAND ----------

pat_dataframe

# COMMAND ----------

model_df = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/model_info.p')
model_df
def add_model_info(df) : 
    merge_df = pd.merge(df, 
                        model_df.reset_index(),
                        left_on = 'TRUModelNumber',
                        right_on = 'index'
                       )
    return merge_df

pat_df = add_model_info(pat_dataframe)
pat_df.head()

# COMMAND ----------

model_counts = pat_df.model.value_counts()
n_models = (model_counts.values > 100).sum()
model_cond_list = [pat_df.model == x for x in model_counts.index[:n_models]]
model_choice_list = [x for x in model_counts.index[:n_models]]
pat_df['model_clean'] = np.select(model_cond_list, model_choice_list,'other')

# COMMAND ----------

# MAGIC %md ## By Model

# COMMAND ----------

gf, sf = ['model_clean'], ['AlarmCodeMech', 'AlarmCodeTemp', 'MechTempAlarm', 'NonMechTempAlarm'] 
gbdf = pat_df[gf+sf].groupby(gf).agg(['mean','count'])
gbdf.columns = [x + '_' + y for y in sf for x in ['mean','count']]
gbdf = gbdf[['mean_' + y for y in sf] + ['count_AlarmCodeMech']]
gbdf.columns = ['mean_' + y for y in sf] + ['count']
gbdf.sort_values('count',ascending=False)

# COMMAND ----------

on_hours_list = ['start_SwitchOnHours','start_EngineRunHours','start_StandbyHours']
for x in on_hours_list : 
    print(x, np.percentile(pat_df[x], [5,25,50,75,95]))
    print(x, 'exactly zero', len(pat_df[pat_df[x]==0][x]) / len(pat_df[x]))
    pat_df[x + '_quartile'] = pd.qcut(pat_df[pat_df[x]>0][x], 4, ['q1','q2','q3','q4'])
    pat_df[x + '_quartile'].fillna('q1',inplace=True)

# COMMAND ----------

pat_df['start_EngineRunHours_quartile'].value_counts(dropna=False)

# COMMAND ----------

gf, sf = ['model_clean','start_SwitchOnHours_quartile'], ['AlarmCodeMech', 'AlarmCodeTemp', 'MechTempAlarm', 'NonMechTempAlarm'] 
def gbdf_func(df, gf, sf, aggs:list) : 
    gbdf = df[gf+sf].groupby(gf).agg(aggs)
    gbdf.columns = [x + '_' + y for y in sf for x in aggs]
    return gbdf

def gbdf_mean(df, gf, sf, aggs = ['mean','count']) :
    assert 'count' in aggs
    gbdf = gbdf_func(df, gf, sf, aggs)
    gbdf = gbdf[['mean_' + y for y in sf] + ['count_AlarmCodeMech']]
    gbdf.columns = ['mean_' + y for y in sf] + ['count']
    return gbdf

gbdf = gbdf_mean(pat_df, gf, sf)
#gbdf.sort_values('count',ascending=False)
gbdf

# COMMAND ----------

gf, sf = ['model_clean','start_EngineRunHours_quartile'], ['AlarmCodeMech', 'AlarmCodeTemp', 'MechTempAlarm', 'NonMechTempAlarm'] 
gbdf_mean(pat_df, gf, sf)

# COMMAND ----------

gf, sf = ['model_clean','start_StandbyHours_quartile'], ['AlarmCodeMech', 'AlarmCodeTemp', 'MechTempAlarm', 'NonMechTempAlarm'] 
gbdf_mean(pat_df, gf, sf)

# COMMAND ----------

np.percentile(pat_df['length_hours'], [0, 25, 50, 75, 100])

# COMMAND ----------

gbdf_mean(pat_df, ['seg_type'], sf)
