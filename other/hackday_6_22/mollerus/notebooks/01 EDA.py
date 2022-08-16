# Databricks notebook source
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
pd.set_option('display.max_columns', None)

# COMMAND ----------

test_features = pd.read_csv('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/hackday_6_22/dengue_features_test.csv')
train_features = pd.read_csv('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/hackday_6_22/dengue_features_train.csv')
train_labels = pd.read_csv('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/hackday_6_22/dengue_labels_train.csv')

# COMMAND ----------

sj_features = train_features[train_features.city == 'sj']
iq_features = train_features[train_features.city == 'iq']

sj_labels = train_labels[train_labels.city == 'sj']
iq_labels = train_labels[train_labels.city == 'iq']

# COMMAND ----------

train_features

# COMMAND ----------

train_features[train_features.city == 'sj']

# COMMAND ----------

train_features[train_features.city == 'iq']

# COMMAND ----------

train_labels[train_labels.city == 'iq'].total_cases.describe()

# COMMAND ----------

train_labels[train_labels.city == 'sj'].total_cases.describe()

# COMMAND ----------

test_features[test_features.city == 'sj']

# COMMAND ----------

test_features[test_features.city == 'sj'].info()

# COMMAND ----------

test_features[(test_features.city == 'sj') & (test_features.precipitation_amt_mm.isna())]

# COMMAND ----------

train_features[train_features.city == 'sj'].info()

# COMMAND ----------

train_features[(train_features.city == 'sj') & (train_features.ndvi_ne.isna())]

# COMMAND ----------

sj_features.corr()

# COMMAND ----------

iq_features.info()

# COMMAND ----------

iq_features.station_avg_temp_c.corr(iq_features.reanalysis_max_air_temp_k)

# COMMAND ----------

# MAGIC %md #Dirty first pass at modelling, not time features

# COMMAND ----------

import xgboost as xgb

# COMMAND ----------

feature_cols = ['weekofyear', 'ndvi_ne', 'ndvi_nw',
               'ndvi_se', 'ndvi_sw', 'precipitation_amt_mm', 'reanalysis_air_temp_k',
               'reanalysis_avg_temp_k', 'reanalysis_dew_point_temp_k',
               'reanalysis_max_air_temp_k', 'reanalysis_min_air_temp_k',
               'reanalysis_precip_amt_kg_per_m2',
               'reanalysis_relative_humidity_percent', 'reanalysis_sat_precip_amt_mm',
               'reanalysis_specific_humidity_g_per_kg', 'reanalysis_tdtr_k',
               'station_avg_temp_c', 'station_diur_temp_rng_c', 'station_max_temp_c',
               'station_min_temp_c', 'station_precip_mm']

feature_types = list('q'*len(feature_cols)+'c'+'c')

naive_features = train_features[feature_cols]
naive_features['iq'] = pd.get_dummies(train_features.city)['iq']
naive_features['sj'] = pd.get_dummies(train_features.city)['sj']

dtrain = xgb.DMatrix(data=naive_features,
                     label=train_labels['total_cases'],
                     feature_types=feature_types,
                     enable_categorical=True)

# COMMAND ----------

params = {"objective":"reg:squarederror",'colsample_bytree': 0.3,'learning_rate': 0.1,
                'max_depth': 5, 'alpha': 10}
num_round = 2

# COMMAND ----------

cv = xgb.cv(params, dtrain, num_round, nfold=5,
               metrics={'error'}, seed=0,
               callbacks=[xgb.callback.EvaluationMonitor(show_stdv=True)])
#we want MAE tho, so it should be smaller here

# COMMAND ----------

# MAGIC %md #More EDA

# COMMAND ----------

train_labels[train_labels.city == 'iq'].total_cases.plot()

# COMMAND ----------

train_labels[train_labels.city == 'iq']

# COMMAND ----------

sj_train_features = sj_features.iloc[:int(.8*len(sj_features))]
iq_train_features = iq_features.iloc[:int(.8*len(iq_features))]
train_features = pd.concat([sj_train_features,iq_train_features])

sj_val_features = sj_features.iloc[int(.8*len(sj_features)):]
iq_val_features = iq_features.iloc[int(.8*len(iq_features)):]
val_features = pd.concat([sj_val_features,iq_val_features])

sj_train_labels = sj_labels.iloc[:int(.8*len(sj_features))]
iq_train_labels = iq_labels.iloc[:int(.8*len(iq_features))]
train_labels = pd.concat([sj_train_labels,iq_train_labels])

sj_val_labels = sj_labels.iloc[int(.8*len(sj_features)):]
iq_val_labels = iq_labels.iloc[int(.8*len(iq_features)):]
val_labels = pd.concat([sj_val_labels,iq_val_labels])

# COMMAND ----------

model = xgb.XGBRegressor()
model.fit(train_features[feature_cols],train_labels.total_cases)

# COMMAND ----------

preds = model.predict(val_features[feature_cols])

# COMMAND ----------

from sklearn.metrics import mean_absolute_error
# mean_absolute_error(val_labels.total_cases,preds)

# COMMAND ----------

from sklearn.preprocessing import MinMaxScaler
def plot_feature(feature_df, labels, feature,rolling):
    
    if rolling:
        feature_ser = feature_df[feature].rolling(10,1).mean()
    else:
        feature_ser = feature_df[feature]
    f_scaler = MinMaxScaler()
    feature_scaled = f_scaler.fit_transform(feature_ser.values.reshape(-1, 1))
    
    t_scaler = MinMaxScaler()
    label_scaled = t_scaler.fit_transform(labels.values.reshape(-1, 1))
    
    fig, ax = plt.subplots(figsize=(12,6))
    ax.plot(feature_scaled[:])
    ax.plot(label_scaled[:])
    plt.show()

# COMMAND ----------

sj_features.columns

# COMMAND ----------

plot_feature(feature_df=sj_features, labels=sj_labels.total_cases, feature='reanalysis_air_temp_k',rolling=True)

# COMMAND ----------

plot_feature(feature_df=sj_features, labels=sj_labels.total_cases, feature='ndvi_se',rolling=True)

# COMMAND ----------

plot_feature(feature_df=iq_features, labels=iq_labels.total_cases, feature='station_precip_mm',rolling=True)

# COMMAND ----------

iq_labels[iq_labels.total_cases == iq_labels.total_cases.max()]

# COMMAND ----------

sj_labels[sj_labels.total_cases == sj_labels.total_cases.max()]

# COMMAND ----------

sj_features.loc[200]

# COMMAND ----------

# MAGIC %md Lets look at features from preceding winter

# COMMAND ----------

#first interpolate
for col in sj_features[sj_features.columns[4:]]:
    sj_features[col] = sj_features[col].interpolate()
    
for col in iq_features[iq_features.columns[4:]]:
    iq_features[col] = iq_features[col].interpolate()

# COMMAND ----------

def create_rolling_feature(df,col,n_lags,min_window):
    return df[col].rolling(n_lags,min_window).mean()
    

# COMMAND ----------

sj_features.columns

# COMMAND ----------

sample_cols = [
    'city', 'year', 'weekofyear', 'week_start_date', 'ndvi_ne', 'ndvi_nw',
    'ndvi_se', 'ndvi_sw','reanalysis_air_temp_k','reanalysis_min_air_temp_k',
    'reanalysis_max_air_temp_k','reanalysis_tdtr_k','station_precip_mm'
]
sj_features = sj_features[sample_cols]
iq_features = iq_features[sample_cols]
               

# COMMAND ----------

sj_features['mean_veg'] = (sj_features.ndvi_ne + sj_features.ndvi_nw + sj_features.ndvi_se + sj_features.ndvi_sw)/4

# COMMAND ----------

sj_features['min_veg'] = sj_features[['ndvi_ne','ndvi_nw','ndvi_se','ndvi_sw']].min(axis=1)

# COMMAND ----------

iq_features['mean_veg'] = (iq_features.ndvi_ne + iq_features.ndvi_nw + iq_features.ndvi_se + iq_features.ndvi_sw)/4
iq_features['min_veg'] = iq_features[['ndvi_ne','ndvi_nw','ndvi_se','ndvi_sw']].min(axis=1)

# COMMAND ----------

for col in ['mean_veg','min_veg','reanalysis_air_temp_k','reanalysis_min_air_temp_k','reanalysis_max_air_temp_k','reanalysis_tdtr_k','station_precip_mm']:
    sj_features[f'{col}_rolling'] = create_rolling_feature(sj_features,col,n_lags=10,min_window=1)
    iq_features[f'{col}_rolling'] = create_rolling_feature(iq_features,col,n_lags=10,min_window=1)
    
    for lag in [1,2,4,10,20,30,40,52]:
        sj_features[f'{col}_{lag}_week_lag'] = sj_features[f'{col}_rolling'].shift(lag)
        iq_features[f'{col}_{lag}_week_lag'] = iq_features[f'{col}_rolling'].shift(lag)

# COMMAND ----------

def split_train_score(sj_features,iq_features,sj_labels,iq_labels,params):
    
    sj_train_features = sj_features.iloc[:int(.8*len(sj_features))]
    iq_train_features = iq_features.iloc[:int(.8*len(iq_features))]
    train_features = pd.concat([sj_train_features,iq_train_features])
    train_features = pd.get_dummies(train_features,columns=['city'])

    sj_val_features = sj_features.iloc[int(.8*len(sj_features)):]
    iq_val_features = iq_features.iloc[int(.8*len(iq_features)):]
    val_features = pd.concat([sj_val_features,iq_val_features])
    val_features = pd.get_dummies(val_features,columns=['city'])

    sj_train_labels = sj_labels.iloc[:int(.8*len(sj_features))]
    iq_train_labels = iq_labels.iloc[:int(.8*len(iq_features))]
    train_labels = pd.concat([sj_train_labels,iq_train_labels])

    sj_val_labels = sj_labels.iloc[int(.8*len(sj_features)):]
    iq_val_labels = iq_labels.iloc[int(.8*len(iq_features)):]
    val_labels = pd.concat([sj_val_labels,iq_val_labels])
    
    model = xgb.XGBRegressor(**params)
    model.fit(train_features,train_labels.total_cases)
    
    model.fit(train_features,train_labels.total_cases)
    
    train_preds = model.predict(train_features)
    val_preds = model.predict(val_features)
    
    print(len(sj_train_labels),'sj train rows')
    print(len(iq_train_labels),'iq train rows')
    
    print(len(sj_val_labels),'sj val rows')
    print(len(iq_val_labels),'iq val rows')
    
    print('val score:',mean_absolute_error(val_labels.total_cases,val_preds))
    return model,train_features.columns,train_features,preds

# COMMAND ----------

params = {
    'n_estimators':10,
#     'colsample_bytree':.5,
#     'max_depth':5,
#     'reg_lambda':1
}
model,feature_names,train_features,preds = split_train_score(sj_features.drop(['year','week_start_date'],axis=1),
                                                          iq_features.drop(['year','week_start_date'],axis=1),
                                                          sj_labels,
                                                          iq_labels,
                                                            params)

# COMMAND ----------

fig, ax = plt.subplots(figsize=(12,6))
ax.plot(preds[:188])
ax.plot(sj_labels[-150:].total_cases.values)
plt.show()

# COMMAND ----------

fig, ax = plt.subplots(figsize=(12,6))
ax.plot(preds[188:])
ax.plot(iq_labels[-104:].total_cases.values)
plt.show()

# COMMAND ----------

from xgboost import plot_importance
fig, ax = plt.subplots(figsize=(12,24))
plt.barh(feature_names, model.feature_importances_)

# COMMAND ----------

import shap
explainer = shap.TreeExplainer(model)
shap_values = explainer.shap_values(train_features)

# COMMAND ----------

shap.summary_plot(shap_values, train_features, plot_type="bar")


# COMMAND ----------

feature_names

# COMMAND ----------

trimmed_feature_cols = ['weekofyear','city','reanalysis_min_air_temp_k_4_week_lag','reanalysis_max_air_temp_k_30_week_lag',
                       'reanalysis_tdtr_k_52_week_lag','']

model,feature_names,train_features,preds = split_train_score(sj_features.drop(['year','week_start_date'],axis=1).iloc[:],
                                                          iq_features.drop(['year','week_start_date'],axis=1).iloc[:],
                                                          sj_labels.iloc[:],
                                                          iq_labels.iloc[:],
                                                            n_estimators=10)

# COMMAND ----------

# MAGIC %md Create features for preceding seasons

# COMMAND ----------

sj_features['week_start_date'] = pd.to_datetime(sj_features['week_start_date'],yearfirst=True)
sj_features.set_index('week_start_date').iloc[:200].reanalysis_air_temp_k.plot()

# COMMAND ----------

iq_features['week_start_date'] = pd.to_datetime(iq_features['week_start_date'],yearfirst=True)
iq_features.set_index('week_start_date').iloc[:200].reanalysis_air_temp_k.plot()

# COMMAND ----------

sj_features['quarter'] = sj_features.week_start_date.dt.quarter

# COMMAND ----------

sj_features

# COMMAND ----------

sj_features['prec_winter_year'] = sj_features.year
sj_features['prec_winter_quarter'] = 1

sj_features['prec_summer_year'] = np.where(sj_features.quarter.isin([1,2,3]),sj_features.year-1,sj_features.year)
sj_features['prec_summer_quarter'] = 3

# COMMAND ----------

sj_features.columns

# COMMAND ----------

prec_season_cols = [
    'ndvi_ne', 'ndvi_nw','ndvi_se', 'ndvi_sw', 'reanalysis_air_temp_k','reanalysis_min_air_temp_k', 'reanalysis_max_air_temp_k',
       'reanalysis_tdtr_k', 'station_precip_mm', 'mean_veg', 'min_veg','mean_veg_rolling', 'min_veg_rolling',
    'reanalysis_air_temp_k_rolling','reanalysis_min_air_temp_k_rolling','reanalysis_max_air_temp_k_rolling','reanalysis_tdtr_k_rolling',
    'station_precip_mm_rolling'
]

sj_agg_mean = sj_features.groupby(['year','quarter'],as_index=False)[prec_season_cols].mean()
sj_agg_min = sj_features.groupby(['year','quarter'],as_index=False)[prec_season_cols].min()
sj_agg_max = sj_features.groupby(['year','quarter'],as_index=False)[prec_season_cols].max()

# COMMAND ----------

sj_agg_mean

# COMMAND ----------

m_sj_features = pd.merge(sj_features,
                         sj_agg_mean,
                         how='left',
                         left_on=['prec_winter_year','prec_winter_quarter'],
                         right_on=['year','quarter'],
                         suffixes=[None,'_prec_winter_mean']).drop(columns=['year_prec_winter_mean','quarter_prec_winter_mean'])

m_sj_features = pd.merge(m_sj_features,
                         sj_agg_min,
                         how='left',
                         left_on=['prec_winter_year','prec_winter_quarter'],
                         right_on=['year','quarter'],
                         suffixes=[None,'_prec_winter_min']).drop(columns=['year_prec_winter_min','quarter_prec_winter_min'])

m_sj_features = pd.merge(m_sj_features,
                         sj_agg_max,
                         how='left',
                         left_on=['prec_winter_year','prec_winter_quarter'],
                         right_on=['year','quarter'],
                         suffixes=[None,'_prec_winter_max']).drop(columns=['year_prec_winter_max','quarter_prec_winter_max'])

# COMMAND ----------

m_sj_features = pd.merge(m_sj_features,
                         sj_agg_mean,
                         how='left',
                         left_on=['prec_summer_year','prec_summer_quarter'],
                         right_on=['year','quarter'],
                         suffixes=[None,'_prec_summer_mean']).drop(columns=['year_prec_summer_mean','quarter_prec_summer_mean'])
m_sj_features = pd.merge(m_sj_features,
                         sj_agg_min,
                         how='left',
                         left_on=['prec_summer_year','prec_summer_quarter'],
                         right_on=['year','quarter'],
                         suffixes=[None,'_prec_summer_min']).drop(columns=['year_prec_summer_min','quarter_prec_summer_min'])
m_sj_features = pd.merge(m_sj_features,
                         sj_agg_max,
                         how='left',
                         left_on=['prec_summer_year','prec_summer_quarter'],
                         right_on=['year','quarter'],
                         suffixes=[None,'_prec_summer_max']).drop(columns=['year_prec_summer_max','quarter_prec_summer_max'])

# COMMAND ----------

sj_features

# COMMAND ----------

m_sj_features = m_sj_features.drop(columns=['quarter','prec_winter_year','prec_winter_quarter','prec_summer_year','prec_summer_quarter'])

# COMMAND ----------

iq_features['prec_winter_year'] = np.where(iq_features.quarter.isin([1,2,3]),iq_features.year-1,iq_features.year)
iq_features['prec_winter_quarter'] = 3

iq_features['prec_summer_year'] = iq_features.year-1
iq_features['prec_summer_quarter'] = 4

# COMMAND ----------

iq_features['quarter'] = iq_features.week_start_date.dt.quarter

iq_agg_mean = iq_features.groupby(['year','quarter'],as_index=False)[prec_season_cols].mean()
iq_agg_min = iq_features.groupby(['year','quarter'],as_index=False)[prec_season_cols].min()
iq_agg_max = iq_features.groupby(['year','quarter'],as_index=False)[prec_season_cols].max()

# COMMAND ----------

m_iq_features = pd.merge(iq_features,
                         iq_agg_mean,
                         how='left',
                         left_on=['prec_winter_year','prec_winter_quarter'],
                         right_on=['year','quarter'],
                         suffixes=[None,'_prec_winter_mean']).drop(columns=['year_prec_winter_mean','quarter_prec_winter_mean'])

m_iq_features = pd.merge(m_iq_features,
                         iq_agg_min,
                         how='left',
                         left_on=['prec_winter_year','prec_winter_quarter'],
                         right_on=['year','quarter'],
                         suffixes=[None,'_prec_winter_min']).drop(columns=['year_prec_winter_min','quarter_prec_winter_min'])

m_iq_features = pd.merge(m_iq_features,
                         iq_agg_max,
                         how='left',
                         left_on=['prec_winter_year','prec_winter_quarter'],
                         right_on=['year','quarter'],
                         suffixes=[None,'_prec_winter_max']).drop(columns=['year_prec_winter_max','quarter_prec_winter_max'])

m_iq_features = pd.merge(m_iq_features,
                         iq_agg_mean,
                         how='left',
                         left_on=['prec_summer_year','prec_summer_quarter'],
                         right_on=['year','quarter'],
                         suffixes=[None,'_prec_summer_mean']).drop(columns=['year_prec_summer_mean','quarter_prec_summer_mean'])
m_iq_features = pd.merge(m_iq_features,
                         iq_agg_min,
                         how='left',
                         left_on=['prec_summer_year','prec_summer_quarter'],
                         right_on=['year','quarter'],
                         suffixes=[None,'_prec_summer_min']).drop(columns=['year_prec_summer_min','quarter_prec_summer_min'])
m_iq_features = pd.merge(m_iq_features,
                         iq_agg_max,
                         how='left',
                         left_on=['prec_summer_year','prec_summer_quarter'],
                         right_on=['year','quarter'],
                         suffixes=[None,'_prec_summer_max']).drop(columns=['year_prec_summer_max','quarter_prec_summer_max'])

# COMMAND ----------

m_iq_features = m_iq_features.drop(columns=['quarter','prec_winter_year','prec_winter_quarter','prec_summer_year','prec_summer_quarter'])

# COMMAND ----------

m_iq_features

# COMMAND ----------

params = {
    'n_estimators':20,
    'colsample_bytree':.5,
    'max_depth':6,
    'reg_lambda':10
}
model,feature_names,train_features,preds = split_train_score(m_sj_features.drop(['year','week_start_date'],axis=1).iloc[52:],
                                                          m_iq_features.drop(['year','week_start_date'],axis=1).iloc[52:],
                                                          sj_labels.iloc[52:],
                                                          iq_labels.iloc[52:],
                                                           params)

# COMMAND ----------

fig, ax = plt.subplots(figsize=(12,6))
ax.plot(preds[:188])
ax.plot(sj_labels[-188:].total_cases.values)
plt.show()

# COMMAND ----------

print(model.get_booster().get_dump())


# COMMAND ----------


