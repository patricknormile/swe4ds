# Databricks notebook source
# MAGIC %md #Title

# COMMAND ----------

# MAGIC %pip install geopandas

# COMMAND ----------

# MAGIC %pip install xgboost

# COMMAND ----------

# MAGIC %pip install scikit-optimize

# COMMAND ----------

# MAGIC %pip install mlflow

# COMMAND ----------

# MAGIC %pip install hyperopt

# COMMAND ----------

import pandas as pd
import numpy as np 
import os
import geopandas as gpd
from collections import defaultdict
from shapely.geometry import Point
from pyspark.sql import SQLContext
from functools import reduce
import mlflow
import mlflow.sklearn
import mlflow.xgboost
mlflow.sklearn.autolog()
mlflow.xgboost.autolog()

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
# MAGIC 
# MAGIC This actually leads to some data leakage, fix in the future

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
from sklearn.preprocessing import MinMaxScaler, StandardScaler, PolynomialFeatures, FunctionTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import log_loss, f1_score, precision_score, recall_score, accuracy_score, roc_auc_score
from sklearn.feature_selection import SelectKBest, mutual_info_classif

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

X_0_train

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

# MAGIC %md ### Model with interaction terms
# MAGIC 
# MAGIC Only going to order 2 right now. Could in theory go to order 3 to combine model, age, and shipment length.

# COMMAND ----------

# MAGIC %md Interraction terms that make sense

# COMMAND ----------

model_cols = [*model_dummies.columns]
time_col = ['start_SwitchOnHours']
length_cols = [f'length_q{i}' for i in range(1,5)]
cols_want = ['1'] + \
    model_cols + \
    time_col + \
    length_cols + \
    [' '.join([x, y]) for x in model_cols for y in time_col] + \
    [' '.join([x, y]) for x in time_col for y in length_cols] + \
    [' '.join([x, y]) for x in model_cols for y in length_cols]

# COMMAND ----------

X_0.max(axis=0)

# COMMAND ----------

pf = PolynomialFeatures(degree=2,interaction_only=True)
#selector = SelectKBest(score_func = mutual_info_classif, k = 20)
pf.fit(X_0_train)
X_0_train_poly = pf.transform(X_0_train)
X_cols_in = [*X_0.columns]
poly_feature_names = pf.get_feature_names(X_cols_in)

scaler_0 = MinMaxScaler()

def selector_function(X) :
    df = pd.DataFrame(X, columns=poly_feature_names) 
    df = df[cols_want]
    return df

selector = FunctionTransformer(selector_function)

pipeline_steps_0 = []

# add polynomial features
pipeline_steps_0.append(('polynomial_features', pf))

# add selector
pipeline_steps_0.append(('feature_selector', selector))

# add scaler
pipeline_steps_0.append(('scaler', scaler_0))

preprocess_pipe = Pipeline(steps = pipeline_steps_0)

X_0_train_process = preprocess_pipe.fit_transform(X_0_train)

# COMMAND ----------

X_0_test_process = preprocess_pipe.transform(X_0_test)

# COMMAND ----------

lr_int_ests = dict(zip(y_variables,[LogisticRegression(penalty='l2',C=500, class_weight='balanced') for x in range(4)]))

for k,v in lr_int_ests.items() :
    print(f"********************* {k} *********************")
    v = fit_score_model(v, X_0_train_process, X_0_test_process, y_vecs_dict[k], y_vecs_test_dict[k])
    lr_int_ests[k] = v
    print("\n\n")

# COMMAND ----------

print("ODDS RATIO")
for k in lr_int_ests : 
    print(k)
    coef_dict = dict(zip(cols_want,lr_int_ests[k].coef_.ravel()))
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
    v = fit_score_model(v, X_1_train, X_1_test, y_vecs_dict[k], y_vecs_test_dict[k])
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
# MAGIC 
# MAGIC need to separate out age by model since that feature is wild for mechanical heat alarms.

# COMMAND ----------

# MAGIC %md 
# MAGIC # Linear Model with DeCoupled Mechanical Age
# MAGIC 
# MAGIC This model actually does a terrible job
# MAGIC 
# MAGIC Remove

# COMMAND ----------

"""
X = pd.concat(
    [
        model_dummies,
        pat_df['start_SwitchOnHours'],
        #pd.Series(seg_type_ctrl, name='shipping'),
        length_ctrl_dummies
    ],
    axis=1
)

def get_minmax_model(X, flds, timefld)  :
"""
#    #X - dataframe 
#    #flds - dummy variable fields in dataframe X to filter by
#    #timefld - name of time field you want to find relationship by (ex. start_SwitchOnHours)
    
#    #returns - dict of flds and minmax for scaling
    
#    #use on train data to avoid data leakage
"""
    
    def _subdf_minmax(X, fld, timefld) : 
        subX = X[X[fld]==1][timefld]
        xmin, xmax = subX.min(), subX.max()
        return xmin, xmax
    outdict = {fld : _subdf_minmax(X, fld, timefld) for fld in flds}
    return outdict

def transform_minmax_model(X, flds, timefld, minmaxdict) : 
"""
#    #use result of previous function to transform dataset 
#    #use same minmaxdict on train & test
#    #create minmaxdict from train set
"""
    outdf = pd.DataFrame()
    for fld in flds : 
        subX = X[X[fld] == 1]
        xmin, xmax = minmaxdict[fld]
        subX[timefld] = (xmax - subX[timefld]) / (xmax - xmin)
        outdf = pd.concat([outdf, subX])
        
    return outdf"""

# COMMAND ----------

"""
X_train, X_test, y_mech_train, y_mech_test, y_temp_train, y_temp_test, y_mt_train, y_mt_test, y_nmt_train, y_nmt_test = train_test_split(
    X, *(pat_df[x].values for x in y_variables),
    test_size=0.2,
    random_state=990,
)
dummy_vars_model = [*model_dummies.columns]
timefield = 'start_SwitchOnHours'

scl_dict = get_minmax_model(X_train, dummy_vars_model, timefield)
X_train_scl = transform_minmax_model(X_train, dummy_vars_model, timefield, scl_dict) 
X_test_scl = transform_minmax_model(X_test, dummy_vars_model, timefield, scl_dict)

X_train_scl.values.min(), X_train_scl.values.max(), X_test_scl.values.min(), X_test_scl.values.max()"""

# COMMAND ----------

#cv_output(X_train_scl, [y_mech_train, y_temp_train, y_mt_train, y_nmt_train], y_variables)

# COMMAND ----------

"""
y_vecs = [y_mech_train, y_temp_train, y_mt_train, y_nmt_train]
y_vecs_test = [y_mech_test, y_temp_test, y_mt_test, y_nmt_test]
y_vecs_dict = dict(zip(y_variables, y_vecs))
y_vecs_test_dict = dict(zip(y_variables, y_vecs_test))
lr_ests = dict(zip(y_variables,[LogisticRegression(penalty='l2',C=500, class_weight='balanced') for x in range(4)]))
for k,v in lr_ests.items() :
    print(f"********************* {k} *********************")
    v = fit_score_model(v, X_train_scl, X_test_scl, y_vecs_dict[k], y_vecs_test_dict[k])
    lr_ests[k] = v
    print("\n\n")
    """

# COMMAND ----------

"""
print("ODDS RATIO")
for k in lr_ests : 
    print(k)
    coef_dict = dict(zip([*X_train_scl.columns],lr_ests[k].coef_.ravel()))
    for k,v in coef_dict.items() : 
        print("\t",k,":",np.exp(v))
    print("\n")"""

# COMMAND ----------

# MAGIC %md # Nonlinear model
# MAGIC 
# MAGIC Use XGBoost as the non-linear model
# MAGIC 
# MAGIC In future, change to hyperopt and work with mlflow

# COMMAND ----------

from skopt import BayesSearchCV
from skopt.space import Real, Integer, Categorical
from xgboost import XGBClassifier
from sklearn.metrics import make_scorer

def get_tuned_clf(classifier, search_space, cv, scorer, X_train, y_train) : 
    bayes_search = BayesSearchCV(
        estimator=classifier,
        search_spaces=search_space,
        n_jobs=-1,
        cv=cv,
        scoring=scorer,
        verbose=1,
        random_state=291,
        n_iter=50
    )
    bayes_search.fit(X_train,y_train)
    return bayes_search
scorer = make_scorer(log_loss)

# COMMAND ----------

# MAGIC %md In future, use hyperopt instead of skopt because mlflow tracks the skopt trials as sklearn experiements and it doesn't actually show the scores. hyperopt will make it easier to see the scores and how the model does. you can also parallelize hyperopt to make it faster. 

# COMMAND ----------

def sample_weight_array(y_train) :
    sample_weight = len(y_train) / (len(np.unique(y_train)) * np.bincount(y_train))
    weight_array = np.ones(len(y_train), dtype='float')
    for i, x in enumerate(y_train) : 
        weight_array[i] = sample_weight[x]
    return weight_array

def create_xgb(X_train, y_train) :
    cnts = np.bincount(y_train)
    weight_array = sample_weight_array(y_train)
    xgb = XGBClassifier(
        objective='binary:logistic',
        seed=78,
        n_jobs=-1,
        sample_weight=weight_array,
        scale_pos_weight = cnts[0] / cnts[1],
        eval_metric='logloss'
    )
    XGBOOST_CLASSIFICATION_SEARCH_SPACES = {
        'learning_rate': Real(0.01, 1, prior='log-uniform'),
        'eta': Real(0.005, 1),
        'min_child_weight': Integer(1, 8),
        'n_estimators': Integer(50, 1500),
        'max_depth': Integer(1, 15),
        'subsample': Real(0.1, 1),
        'colsample': Real(0.5, 1),
        'colsample_bynode': Real(0.5, 1),
        'colsample_bylevel': Real(1e-6, 1),
        'gamma': Real(0, 0.5),
        'alpha': Real(0.01, 10, prior='log-uniform'),
        'lambda': Real(0.01, 10, prior='log-uniform'),
        'colsample_bytree': Real(1e-6, 1),
        'importance_type': Categorical(['gain', 'weight', 'cover', 'total_gain', 'total_cover'])
    }    
    cv = KFold(n_splits=3, random_state=1, shuffle=True)
    xgb_bayes_search = get_tuned_clf(
        xgb,
        XGBOOST_CLASSIFICATION_SEARCH_SPACES,
        cv,
        scorer,
        X_train,
        y_train
    )
    return xgb_bayes_search

def create_xgb_params(X_train, y_train, **kwargs) :
    params = kwargs
    params['sample_weight'] = sample_weight_array(y_train)
    xgb = XGBClassifier(**params)
    xgb.fit(X_train, y_train)
    return xgb

# COMMAND ----------

X_0_train, X_0_test, y_mech_train, y_mech_test, y_temp_train, y_temp_test, y_mt_train, y_mt_test, y_nmt_train, y_nmt_test = train_test_split(
    X_0, *(pat_df[x].values for x in y_variables),
    test_size=0.2,
    random_state=990,
)
mm_scl = MinMaxScaler()
X_0_train_scl = mm_scl.fit_transform(X_0_train)
X_0_test_scl = mm_scl.transform(X_0_test)

# COMMAND ----------

#run this to fit & hyperparameter train new model
#xgb_mt = create_xgb(X_0_train_scl, y_mt_train)
#otherwise, use parameter set
xgb_mt_param_set = {'objective': 'binary:logistic',
 'use_label_encoder': False,
 'base_score': 0.5,
 'booster': 'gbtree',
 'callbacks': None,
 'colsample_bylevel': 1.0,
 'colsample_bynode': 1.0,
 'colsample_bytree': 1e-06,
 'early_stopping_rounds': None,
 'enable_categorical': False,
 'eval_metric': 'logloss',
 'gamma': 0.0,
 'gpu_id': -1,
 'grow_policy': 'depthwise',
 'importance_type': 'cover',
 'interaction_constraints': '',
 'learning_rate': 0.01,
 'max_bin': 256,
 'max_cat_to_onehot': 4,
 'max_delta_step': 0,
 'max_depth': 1,
 'max_leaves': 0,
 'min_child_weight': 1,
 'missing': np.nan,
 'monotone_constraints': '()',
 'n_estimators': 1348,
 'n_jobs': -1,
 'num_parallel_tree': 1,
 'predictor': 'auto',
 'random_state': 78,
 'reg_alpha': 0.061979983,
 'reg_lambda': 0.0219728053,
 'sampling_method': 'uniform',
 'scale_pos_weight': 32.2896174863388,
 'subsample': 0.9438967744884176,
 'tree_method': 'exact',
 'validate_parameters': 1,
 'verbosity': None,
 'seed': 78,
 'alpha': 0.0619799825802746,
 'colsample': 1.0,
 'eta': 0.02691981119391711,
 'lambda': 0.021972805412293777}

xgb_mt = create_xgb_params(X_0_train_scl, y_mt_train, **xgb_mt_param_set)

# COMMAND ----------

#xgb_mt_pol = create_xgb(X_0_train_process, y_mt_train)

# COMMAND ----------

def score_model(fittedmodel, X_test, y_test) : 
    
    preds = fittedmodel.predict(X_test)
    probas = fittedmodel.predict_proba(X_test)[:,1]
    print(f"Class Positive percent: {round(y_test.mean()*100,2)}%")
    print(f"Accuracy: {accuracy_score(y_test,preds)}")
    print(f"Recall: {recall_score(y_test,preds)}")
    print(f"Precision: {precision_score(y_test,preds)}")
    print(f"F1 score: {f1_score(y_test,preds)}")
    print(f"ROC AUC: {roc_auc_score(y_test, probas)}")
    print(f"LogLoss: {log_loss(y_test, probas)}")
score_model(xgb_mt, X_0_test_scl, y_mt_test)

# COMMAND ----------

# MAGIC %md ### This does basically as well as the logistic regression trained on the same dataset
# MAGIC 
# MAGIC ********************* MechTempAlarm *********************
# MAGIC 
# MAGIC 2022/04/29 15:11:15 INFO mlflow.utils.autologging_utils: Created MLflow autologging run with ID 'cd79e0ed853b447ea2738956902d93b9', which will track hyperparameters, performance metrics, model artifacts, and lineage information for the current sklearn workflow
# MAGIC 
# MAGIC Class Positive percent: 3.0%
# MAGIC 
# MAGIC Accuracy: 0.706500328299409
# MAGIC 
# MAGIC Recall: 0.6274509803921569
# MAGIC 
# MAGIC Precision: 0.06956521739130435
# MAGIC 
# MAGIC F1 score: 0.12524461839530332
# MAGIC 
# MAGIC ROC AUC: 0.7140678282182438
# MAGIC 
# MAGIC LogLoss: 0.5377254839592319

# COMMAND ----------

#params = xgb_mt_pol.best_estimator_.get_params()

# COMMAND ----------

# MAGIC %md #### XGB with interractions
# MAGIC 
# MAGIC this model did not do very well, unless I set parameters to same as above model, then it does essentially the same

# COMMAND ----------

#xgb_mt_pol2 = create_xgb_params(X_0_train_process, y_mt_train, **params)
xgb_mt_pol2 = create_xgb_params(X_0_train_process, y_mt_train, **xgb_mt_param_set)

# COMMAND ----------

log_loss(y_mt_test,xgb_mt_pol2.predict_proba(X_0_test_process)[:,1],eps=0.0000001)

# COMMAND ----------

score_model(xgb_mt_pol2, X_0_test_process, y_mt_test)

# COMMAND ----------

try : 
    paramsout = xgb_mt.best_estimator_.get_params()
except : 
    paramsout = xgb_mt.get_params()
paramsout

# COMMAND ----------

# MAGIC %md ## XGB on decoupled data set
# MAGIC 
# MAGIC Remove

# COMMAND ----------

"""
X_train, X_test, y_mech_train, y_mech_test, y_temp_train, y_temp_test, y_mt_train, y_mt_test, y_nmt_train, y_nmt_test = train_test_split(
    X, *(pat_df[x].values for x in y_variables),
    test_size=0.2,
    random_state=990,
)
dummy_vars_model = [*model_dummies.columns]
timefield = 'start_SwitchOnHours'

scl_dict = get_minmax_model(X_train, dummy_vars_model, timefield)
X_train_scl = transform_minmax_model(X_train, dummy_vars_model, timefield, scl_dict) 
X_test_scl = transform_minmax_model(X_test, dummy_vars_model, timefield, scl_dict)

X_train_scl.values.min(), X_train_scl.values.max(), X_test_scl.values.min(), X_test_scl.values.max()"""

# COMMAND ----------

"""
# Run to retrain & hyperparameter optimize
#xgb_mt_decoup = create_xgb(X_train_scl, y_mt_train)

# or use already found parameter set
xgb_mt_decoup_param_set = {'objective': 'binary:logistic',
 'use_label_encoder': False,
 'base_score': 0.5,
 'booster': 'gbtree',
 'callbacks': None,
 'colsample_bylevel': 1e-06,
 'colsample_bynode': 0.5,
 'colsample_bytree': 1.0,
 'early_stopping_rounds': None,
 'enable_categorical': False,
 'eval_metric': 'logloss',
 'gamma': 0.5,
 'gpu_id': -1,
 'grow_policy': 'depthwise',
 'importance_type': 'weight',
 'interaction_constraints': '',
 'learning_rate': 1.0,
 'max_bin': 256,
 'max_cat_to_onehot': 4,
 'max_delta_step': 0,
 'max_depth': 1,
 'max_leaves': 0,
 'min_child_weight': 1,
 'missing': np.nan,
 'monotone_constraints': '()',
 'n_estimators': 50,
 'n_jobs': -1,
 'num_parallel_tree': 1,
 'predictor': 'auto',
 'random_state': 78,
 'reg_alpha': 10,
 'reg_lambda': 10,
 'sampling_method': 'uniform',
 'scale_pos_weight': 32.2896174863388,
 'subsample': 0.1,
 'tree_method': 'exact',
 'validate_parameters': 1,
 'verbosity': None,
 'seed': 78,
 'alpha': 10.0,
 'colsample': 0.5377775076789089,
 'eta': 1.0,
 'lambda': 10.0}
xgb_mt_decoup = create_xgb_params(X_train_scl, y_mt_train, **xgb_mt_decoup_param_set)"""

# COMMAND ----------

#score_model(xgb_mt_decoup, X_test_scl, y_mt_test)

# COMMAND ----------

# MAGIC %md ### This does similar compared to LR on decoupled data set
# MAGIC ********************* MechTempAlarm *********************
# MAGIC 
# MAGIC 2022/04/29 15:54:04 INFO mlflow.utils.autologging_utils: Created MLflow autologging run with ID '8eba236dd52e4e9fa8c608327fdc261a', which will track hyperparameters, performance metrics, model artifacts, and lineage information for the current sklearn workflow
# MAGIC 
# MAGIC Class Positive percent: 3.0%
# MAGIC 
# MAGIC Accuracy: 0.5305318450426789
# MAGIC 
# MAGIC Recall: 0.5686274509803921
# MAGIC 
# MAGIC Precision: 0.04016620498614958
# MAGIC 
# MAGIC F1 score: 0.07503234152652005
# MAGIC 
# MAGIC ROC AUC: 0.5260483269394715
# MAGIC 
# MAGIC LogLoss: 0.6931475312821618

# COMMAND ----------

#try : 
#    paramsoutdecoup = xgb_mt_decoup.best_estimator_.get_params()
#except AttributeError :
#    paramsoutdecoup = xgb_mt_decoup.get_params()
#paramsoutdecoup

# COMMAND ----------

# MAGIC %md # Pricing Matrix
# MAGIC Take in features (include distribution of continuous features) and spit out probability from different models

# COMMAND ----------

from itertools import product

# COMMAND ----------

in_cols = X_0.columns
model_identity_matrix = np.identity(len([*model_dummies.columns]), dtype='int')
model_feat_dict = {x : model_identity_matrix[i] for i,x in enumerate(model_dummies.columns)}
time_sample = sorted(X_0['start_SwitchOnHours'].sample(50))
length_identity_matrix = np.identity(4, dtype='int')
length_feat_dict = {'length_q' + repr(i+1) : length_identity_matrix[i] for i in range(4)}

def _assemble_inputs_0(model_vals, time, length_vals) : 
    assert len(model_vals) == len(model_dummies.columns), 'model vals wrong length'
    assert sum(model_vals) == 1, 'please choose exactly one model'
    assert len(length_vals) == 4, 'length vals wrong length'
    assert sum(length_vals) == 1, 'please pick one & only one quartile'
    out = pd.DataFrame()
    row = np.array([*model_vals] + [time] + [*length_vals]).reshape((1, len(model_vals)+1+len(length_vals)))
    out = pd.DataFrame(row, columns=in_cols)
    return out

def create_dataframe_0() : 
    df = pd.DataFrame()
    for m, t, l in product(model_feat_dict.values(), time_sample, length_feat_dict.values()) : 
        df = pd.concat([df, _assemble_inputs_0(m,t,l)])
    return df
df_0 = create_dataframe_0()
df_0

# COMMAND ----------

scld_X_matrix = mm_scl.transform(df_0)
poly_X_matrix = preprocess_pipe.transform(df_0)

df_0['LogReg_proba'] = lr_0_ests['MechTempAlarm'].predict_proba(scld_X_matrix)[:,1]
df_0['XGB_proba'] = xgb_mt.predict_proba(scld_X_matrix)[:,1]

#interaction terms

df_0['LogRegInteract_proba'] = lr_int_ests['MechTempAlarm'].predict_proba(poly_X_matrix)[:,1]
df_0['XGBInteract_proba'] = xgb_mt_pol2.predict_proba(poly_X_matrix)[:,1]

df_0

# COMMAND ----------

def pricing_matrix_plot(matrix, model, proba_field) : 
    """
    matrix - pricing matrix
    model - one of fridge models
    proba field - one of the probability fields in pricing matrix
    """
    submatrix = matrix[matrix[model]==1]
    plt.figure()
    lgnd = ['length_q'+repr(i) for i in range(1,5)]
    for i, val in enumerate(lgnd) : 
        newsub = submatrix[submatrix[val] == 1]
        x = newsub['start_SwitchOnHours']
        y = newsub[proba_field]
        plt.plot(x,y)
    plt.legend(lgnd)
    plt.xlabel('Mechanical Age (hours)')
    plt.title(f"{model} failure probability by segment length ({proba_field})" )
    plt.show()
    

for x in model_dummies.columns : 
    pricing_matrix_plot(df_0, x, 'LogReg_proba')

# COMMAND ----------

for x in model_dummies.columns : 
    pricing_matrix_plot(df_0, x, 'XGB_proba')

# COMMAND ----------

for x in model_dummies.columns : 
    pricing_matrix_plot(df_0, x, 'LogRegInteract_proba')

# COMMAND ----------

for x in model_dummies.columns : 
    pricing_matrix_plot(df_0, x, 'XGBInteract_proba')

# COMMAND ----------

def compare_probs_by_model(matrix, model) : 
    """
    matrix - pricing matrix (inputs/outputs)
    model - one of the models
    make sure pricing matrix has fields for LR proba w/&w/o interaction and same for xgb
    """
    submatrix = matrix[matrix[model]==1]
    fig, axs = plt.subplots(2, 2, figsize=(12,7))
    names = np.array([['LogReg_proba','LogRegInteract_proba'],['XGB_proba','XGBInteract_proba']])
    lgnd = ['length_q'+repr(i) for i in range(1,5)]
    for r, nmr in zip(axs, names) : 
        for ax , nm in zip(r, nmr) : 
            for i, val in enumerate(lgnd) : 
                newsub = submatrix[submatrix[val] == 1]
                x = newsub['start_SwitchOnHours']
                y = newsub[nm]
                ax.plot(x,y)
                ax.set_ylim((0.,1.))
                ax.legend(lgnd)
                ax.set_title(f"pred. probs. ({nm})")
    fig.suptitle(model)
    plt.show()

for x in model_dummies.columns : 
    compare_probs_by_model(df_0, x)

# COMMAND ----------

# MAGIC %md ### Next, pricing matrix for disagregated time column
# MAGIC 
# MAGIC Remove

# COMMAND ----------

#X

# COMMAND ----------

#time_sample_model = {x : sorted(X[X[x]==1]['start_SwitchOnHours'].sample(50,replace=True)) for i,x in enumerate(model_dummies.columns)}

# COMMAND ----------

"""
def create_dataframe_1() :
    df = pd.DataFrame()
    for k,m in model_feat_dict.items() : 
        for t in time_sample_model[k] : 
            for l in length_feat_dict.values() : 
                df = pd.concat([df, _assemble_inputs_0(m,t,l)])
                
    return df

df_1 = create_dataframe_1()
df_1"""

# COMMAND ----------

"""
df_1_scl = transform_minmax_model(df_1, dummy_vars_model, timefield, scl_dict)
df_1['LogReg_proba'] = lr_ests['MechTempAlarm'].predict_proba(df_1_scl)[:,1]
df_1['XGB_proba'] = xgb_mt_decoup.predict_proba(df_1_scl)[:,1]
df_1
"""

# COMMAND ----------

#for x in model_dummies.columns : 
#    pricing_matrix_plot(df_1, x, 'LogReg_proba')

# COMMAND ----------

#for x in model_dummies.columns : 
#    pricing_matrix_plot(df_1, x, 'XGB_proba')

# COMMAND ----------

# MAGIC %md # Compare predicted probabilities to frequency

# COMMAND ----------

pat_df

# COMMAND ----------

pd.set_option('max_rows',112)
gbdf_mean(pat_df, ['model_clean','start_SwitchOnHours_quartile','length_quartile'], ['MechTempAlarm'])

# COMMAND ----------

gbdf_mean(pat_df, ['model_clean','length_quartile','start_SwitchOnHours_quartile'], ['MechTempAlarm'])

# COMMAND ----------

# MAGIC %md # Probability Calibration

# COMMAND ----------

# MAGIC %md #### Probabilities are overestimated in all models
# MAGIC 
# MAGIC Substantial overestimation - possibly due to using log-loss as a target (probabilities closer to 0.5 are penalized less) & imbalanced nature

# COMMAND ----------

from sklearn.calibration import calibration_curve

prob_true, proba_lr_means = calibration_curve(y_mt_test, 
                                              lr_0_ests['MechTempAlarm'].predict_proba(X_0_test_scl)[:,1],
                                              n_bins=8,
                                              strategy='uniform'
                                             )

prob_true, proba_lr_means

plt.plot([0, 1], [0, 1], linestyle = '--', label = 'Perfect calibration')
plt.plot(proba_lr_means, prob_true)
plt.title('Logistic Regression Calibration')
plt.show()

# COMMAND ----------

prob_true, proba_xgb_means = calibration_curve(y_mt_test, 
                                              xgb_mt.predict_proba(X_0_test_scl)[:,1],
                                              n_bins=8,
                                              strategy='uniform'
                                             )


plt.plot([0, 1], [0, 1], linestyle = '--', label = 'Perfect calibration')
plt.plot(proba_xgb_means, prob_true)
plt.title('XGBoost calibration')
plt.show()

# COMMAND ----------

prob_true, proba_lr_means = calibration_curve(y_mt_test, 
                                              lr_int_ests['MechTempAlarm'].predict_proba(X_0_test_process)[:,1],
                                              n_bins=8,
                                              strategy='uniform'
                                             )

prob_true, proba_lr_means

plt.plot([0, 1], [0, 1], linestyle = '--', label = 'Perfect calibration')
plt.plot(proba_lr_means, prob_true)
plt.title('Logistic Regression (interaction) Calibration')
plt.show()

# COMMAND ----------

prob_true, proba_xgb_means = calibration_curve(y_mt_test, 
                                              xgb_mt_pol2.predict_proba(X_0_test_process)[:,1],
                                              n_bins=8,
                                              strategy='uniform'
                                             )


plt.plot([0, 1], [0, 1], linestyle = '--', label = 'Perfect calibration')
plt.plot(proba_xgb_means, prob_true)
plt.title('XGBoost (interaction) calibration')
plt.show()

# COMMAND ----------

# MAGIC %md # Save models

# COMMAND ----------

model_dir = "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_models"

# COMMAND ----------

def save_model(model, model_type, path) : 
    assert model_type in ['xgboost','sklearn']
    if model_type == 'xgboost' : 
        mlflow.xgboost.save_model(model, path)
    else : 
        mlflow.sklearn.save_model(model, path)
save_model(lr_0_ests['MechTempAlarm'], 'sklearn', model_dir + "/logistic_regression_no_interaction_may3")
save_model(lr_int_ests['MechTempAlarm'], 'sklearn', model_dir + "/logistic_regression_with_interaction_may3")
save_model(xgb_mt, 'xgboost', model_dir + "/xgboost_no_interaction_may3")
save_model(xgb_mt_pol2, 'xgboost', model_dir + "/xgboost_with_interaction_may3")

# COMMAND ----------

# MAGIC %md # Pricing matrix for output
# MAGIC 
# MAGIC Goal - have a risk-relative output based on series of inputs 
# MAGIC 
# MAGIC User inputs model & how much model has been used, tool outputs "relative risk" for short/long journey
# MAGIC 
# MAGIC Need to have sample from realistic distribution of model/age to find mean "risk"
# MAGIC 
# MAGIC Find relative riskiness for model as well.
# MAGIC 
# MAGIC Input - model, use
# MAGIC 
# MAGIC Output - riskiness compared to other reefers in model, riskiness compared to overall world of reefers

# COMMAND ----------

X_scl_all = np.concatenate([X_0_train_scl, X_0_test_scl])
X_scl_all.shape,X_0_train_scl.shape,X_0_test_scl.shape

X_all_df = pd.DataFrame(X_scl_all, columns=X_0.columns)

X_all_df['predicted_probability'] = xgb_mt.predict_proba(X_scl_all)[:,1]
X_all_df.mean()

# COMMAND ----------

gf,sf = [f'length_q{i}' for i in range(1,5)],['predicted_probability']
dfagg = lambda x : X_all_df[X_all_df[x]==1][gf+sf].groupby(gf).mean().reset_index()
dfextract = lambda df,flds : {y : df[df[y]==1]['predicted_probability'].values[0] for y in flds}

df_agged = pd.DataFrame().from_dict({x : dfextract(dfagg(x), gf) for x in model_dummies.columns}, orient='index')
gf, sf = [*model_dummies.columns], ['predicted_probability']
#df_agged = pd.DataFrame().from_dict({x : dfagg(x) for x in model_dummies.columns},)
df_total_agged = pd.DataFrame().from_dict({x : dfagg(x)['predicted_probability'].values for x in gf}, orient='index')
df_total_agged.columns = ['overall_predicted_prob']
df_relative = df_agged.merge(df_total_agged, left_index=True, right_index=True)
df_relative.to_csv(model_dir + "/overall_pricing.csv")

# COMMAND ----------

age_dist = {x : np.percentile(X_all_df[X_all_df[x]==1]['start_SwitchOnHours'], [0,25,50,75,100]) for x in model_dummies.columns}
age_dist

# COMMAND ----------

age_lookup_idxs = dict(zip(('low', 'medlow', 'medhigh', 'high') , ([0,1], [1,2], [2,3], [3,4])))
age_lookup = lambda model, id0 : age_dist[model][id0]

out_matrix = pd.DataFrame()

for m_k, m_v in model_feat_dict.items() : 
    for a_k, a_v in age_lookup_idxs.items() : 
        for bound, idx in zip( ('lowerbound','upperbound'), a_v) : 
            age_input = age_lookup(m_k, idx)
            row_dict = {'model' : [m_k], 'age' : [a_k], 'bound' : [bound]}
            row_df = pd.DataFrame().from_dict(row_dict, orient='columns')
            for l_k, l_v in length_feat_dict.items() : 
                pred_row = _assemble_inputs_0(m_v, age_input, l_v)
                pred_proba = xgb_mt.predict_proba(pred_row)[:,1]
                row_df[f'{l_k}_prob'] = pred_proba
            out_matrix = pd.concat([out_matrix,row_df])
out_matrix
out_matrix.to_csv(model_dir + '/pricing_matrix_xgb.csv')

# COMMAND ----------

gbdf_mean(pat_df, ['model_clean'], ['MechTempAlarm']).reset_index().to_csv(model_dir + '/actual_rate_by_model.csv')

# COMMAND ----------

# MAGIC %md # File export

# COMMAND ----------

def get_file_url_carrier(file) : 
    s0 = "https://dbc-52ae8aa6-0ea9.cloud.databricks.com/" 
    s1 = "files/shared_uploads/pnormile@parsyl.com/carrier_models/" + file
    s2 = "?o=817889694835938"
    return s0 + s1 + s2
print(get_file_url_carrier('overall_pricing.csv'))
print(get_file_url_carrier('pricing_matrix_xgb.csv'))
print(get_file_url_carrier('actual_rate_by_model.csv'))
