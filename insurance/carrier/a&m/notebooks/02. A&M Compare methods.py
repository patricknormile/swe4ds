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

matt_dataframe.head()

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
    gbdf = gbdf[['mean_' + y for y in sf] + ['count_'+sf[0]]]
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

model_counts_M = matt_dataframe.model.value_counts()
n_models_M = (model_counts_M.values > 100).sum()
model_cond_list_M = [matt_dataframe.model == x for x in model_counts_M.index[:n_models_M]]
model_choice_list_M = [x for x in model_counts_M.index[:n_models_M]]
matt_dataframe['model_clean'] = np.select(model_cond_list_M, model_choice_list_M,'other')

# COMMAND ----------

matt_dataframe['EngineRunHours_quartile'] = pd.qcut(matt_dataframe['EngineRunHours'],4, ['q1','q2','q3','q4'])

# COMMAND ----------

matt_sf = ['mech_fail_flag','temp_alarm_flag','mech_temp_alarm_flag','non_mech_temp_alarm_flag']
gbdf_mean(matt_dataframe, ['model_clean','EngineRunHours_quartile'], matt_sf)

# COMMAND ----------

np.percentile(pat_df['length_hours'], [0, 25, 50, 75, 100])

# COMMAND ----------

# MAGIC %md ## Segment Type (ship/storage)

# COMMAND ----------

gbdf_mean(pat_df, ['seg_type'], sf)

# COMMAND ----------

gbdf_mean(matt_dataframe, ['ship_flag'], matt_sf)
# keep in mind, alarm flag based on one alarm for journey (lower overall alarm rate) but in line with my findings

# COMMAND ----------

# MAGIC %md ## Control for segment length

# COMMAND ----------

ntile_col = lambda col, n : pd.qcut(col, n, ['q'+str(i) for i in range(1,n+1)])
pat_df['length_quartile'] = ntile_col(pat_df['length_hours'], 4)
pat_df['length_decile'] = ntile_col(pat_df['length_hours'], 10)

# COMMAND ----------

gbdf_mean(pat_df, ['model_clean','length_quartile'], sf)

# COMMAND ----------

gbdf_mean(pat_df, ['model_clean','length_decile'], sf)

# COMMAND ----------

matt_dataframe['length_quartile'] = ntile_col(matt_dataframe['length'], 4)
gbdf_mean(matt_dataframe, ['model_clean','length_quartile'], matt_sf)

# COMMAND ----------

# MAGIC %md # Linear Model
# MAGIC 
# MAGIC 
# MAGIC first use a linear model 

# COMMAND ----------

from sklearn.linear_model import LogisticRegression

from sklearn.model_selection import train_test_split,KFold,cross_val_score
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.metrics import log_loss, f1_score, precision_score, recall_score, accuracy_score, roc_auc_score

features_to_use = ['model_clean','length_hours','start_SwitchOnHours']
features_to_use_ctrl = ['model_clean','start_SwitchOnHours_quartile','length_quartile']
y_variables = sf

# COMMAND ----------

model_dummies = pd.get_dummies(pat_df['model_clean'])
sw_hours_feat = np.where(pat_df['start_SwitchOnHours']==0,
                         0.,
                         pat_df['start_SwitchOnHours_quartile'].replace({'q1':0.25,'q2':0.5,'q3':0.75,'q4':1.})
                        )
#seg_type_ctrl = pd.get_dummies(pat_df['seg_type']).iloc[:,0]
length_ctrl_dummies = pd.get_dummies(pat_df['length_quartile'], prefix='length')

# COMMAND ----------

# MAGIC %md ### Model with mechanical age as continuous variable

# COMMAND ----------

X_0 = pd.concat(
    [
        model_dummies,
        pat_df['start_SwitchOnHours'],
        #pd.Series(seg_type_ctrl, name='shipping'),
        length_ctrl_dummies
    ],
    axis=1
)

# COMMAND ----------

X_0_train, X_0_test, y_mech_train, y_mech_test, y_temp_train, y_temp_test, y_mt_train, y_mt_test, y_nmt_train, y_nmt_test = train_test_split(
    X_0, *(pat_df[x].values for x in y_variables),
    test_size=0.2,
    random_state=990,
)
mm_scl = MinMaxScaler()
X_0_train_scl = mm_scl.fit_transform(X_0_train)
X_0_test_scl = mm_scl.transform(X_0_test)
X_0_train_scl.min(), X_0_train_scl.max(), X_0_test_scl.min(), X_0_test_scl.max()

# COMMAND ----------

cv = KFold(n_splits=4, random_state=1, shuffle=True)
def cv_output(X, ys:list, ynames:list) :
    assert len(ys) == len(ynames) 
    for i, y in enumerate(ys) : 
        print(f"*************** Scores for {ynames[i]} ***************", "\n")
        for C in [.0001,.001,.01,.1,.25,1,10,100,500,1000]:
            model = LogisticRegression(penalty='l2',C=C, class_weight='balanced')
            #scores = cross_val_score(model, X_train_scale, y_train, scoring='roc_auc', cv=cv, n_jobs=-1)
            scores = cross_val_score(model, X, y, scoring='neg_log_loss', cv=cv, n_jobs=-1)
            print(C)
            print('mean neg log loss:',np.mean(scores)) #auc not same as log loss is my understanding
        print("\n"*4)
            
cv_output(X_0_train_scl, [y_mech_train, y_temp_train, y_mt_train, y_nmt_train], y_variables)

# COMMAND ----------

y_vecs = [y_mech_train, y_temp_train, y_mt_train, y_nmt_train]
y_vecs_test = [y_mech_test, y_temp_test, y_mt_test, y_nmt_test]
y_vecs_dict = dict(zip(y_variables, y_vecs))
y_vecs_test_dict = dict(zip(y_variables, y_vecs_test))
lr_0_ests = dict(zip(y_variables,[LogisticRegression(penalty='l2',C=500, class_weight='balanced') for x in range(4)]))
def fit_score_model(model, X_train, X_test, y_train, y_test) : 
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    probas = model.predict_proba(X_test)[:,1]
    print(f"Class Positive percent: {round(y_train.mean()*100,2)}%")
    print(f"Accuracy: {accuracy_score(y_test,preds)}")
    print(f"Recall: {recall_score(y_test,preds)}")
    print(f"Precision: {precision_score(y_test,preds)}")
    print(f"F1 score: {f1_score(y_test,preds)}")
    print(f"ROC AUC: {roc_auc_score(y_test, probas)}")
    print(f"LogLoss: {log_loss(y_test, probas)}")
    return model
for k,v in lr_0_ests.items() :
    print(f"********************* {k} *********************")
    v = fit_score_model(v, X_0_train_scl, X_0_test_scl, y_vecs_dict[k], y_vecs_test_dict[k])
    lr_0_ests[k] = v
    print("\n\n")


# COMMAND ----------

print("ODDS RATIO")
for k in lr_0_ests : 
    print(k)
    coef_dict = dict(zip([*X_0_train.columns],lr_0_ests[k].coef_.ravel()))
    for k,v in coef_dict.items() : 
        print("\t",k,":",np.exp(v))
    print("\n")


# COMMAND ----------

# MAGIC %md ### Model with binned mechanical age variable

# COMMAND ----------

X_1 = pd.concat(
    [
        model_dummies,
        pd.Series(sw_hours_feat,name='start_mech_age_quartile'),
        #pd.Series(seg_type_ctrl, name='shipping'),
        length_ctrl_dummies
    ],
    axis=1
)

# COMMAND ----------

X_1_train, X_1_test, y_mech_train, y_mech_test, y_temp_train, y_temp_test, y_mt_train, y_mt_test, y_nmt_train, y_nmt_test = train_test_split(
    X_1, *(pat_df[x].values for x in y_variables),
    test_size=0.2,
    random_state=990,
)
X_1_train.values.min(), X_1_train.values.max(), X_1_test.values.min(), X_1_test.values.max()

# COMMAND ----------

cv_output(X_1_train, [y_mech_train, y_temp_train, y_mt_train, y_nmt_train], y_variables)

# COMMAND ----------

y_vecs = [y_mech_train, y_temp_train, y_mt_train, y_nmt_train]
y_vecs_test = [y_mech_test, y_temp_test, y_mt_test, y_nmt_test]
y_vecs_dict = dict(zip(y_variables, y_vecs))
y_vecs_test_dict = dict(zip(y_variables, y_vecs_test))
lr_1_ests = dict(zip(y_variables,[LogisticRegression(penalty='l2',C=500, class_weight='balanced') for x in range(4)]))
for k,v in lr_1_ests.items() :
    print(f"********************* {k} *********************")
    v = fit_score_model(v, X_0_train_scl, X_0_test_scl, y_vecs_dict[k], y_vecs_test_dict[k])
    lr_1_ests[k] = v
    print("\n\n")

# COMMAND ----------

print("ODDS RATIO")
for k in lr_1_ests : 
    print(k)
    coef_dict = dict(zip([*X_1_train.columns],lr_1_ests[k].coef_.ravel()))
    for k,v in coef_dict.items() : 
        print("\t",k,":",np.exp(v))
    print("\n")


# COMMAND ----------

# MAGIC %md ## Summary of Linear models
# MAGIC 
# MAGIC Overall, models perform essentially the same (because they are essentially the same)
# MAGIC 
# MAGIC The longer a machine has been in use in totallity (mech age), the more likely a mechanical alarm (though effect on heat alarm is smaller).
# MAGIC 
# MAGIC The longer a journey has been running, the more likely a mechanical alarm or heat alarm.
