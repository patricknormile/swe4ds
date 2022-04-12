# Databricks notebook source
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split,KFold,cross_val_score

import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings("ignore")

pd.set_option('display.max_columns', None)

# COMMAND ----------

#read in data
ship_agged = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_ship_agged.p')
stor_agged = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/carrier_stor_agged.p')

# COMMAND ----------

###LOGISTIC REGRESSION###
ship_agged['frozen_flag'] = np.where(ship_agged.SetpointTemp1 < 0,1,0)
ship_agged_sm = ship_agged[['ship_id','AssetName','model','AmbientTemp_max','SwitchOnHours','frozen_flag','temp_alarm_flag']]
ship_agged_sm['shipment_flag'] = 1

stor_agged['frozen_flag'] = np.where(stor_agged.SetpointTemp1 < 0,1,0)
stor_agged_sm = stor_agged[['ship_id','AssetName','model','AmbientTemp_max','SwitchOnHours','frozen_flag','temp_alarm_flag']]
stor_agged_sm['shipment_flag'] = 0

# COMMAND ----------

log_df = pd.concat([ship_agged_sm,stor_agged_sm])

# COMMAND ----------

log_df['model_trim'] = np.where(log_df.model.isin(['Vector 8500','Vector 8500, 8600MT','X4 7300','X4 7300 ADE','X4 7500']),log_df.model,'other')

dummies = pd.get_dummies(log_df['model_trim'])
for col in dummies:
    log_df[col] = dummies[col]

# COMMAND ----------

log_df = log_df[(log_df.AmbientTemp_max < 50) & (log_df.AmbientTemp_max > -10)]

# COMMAND ----------

X = log_df[['AmbientTemp_max','SwitchOnHours','shipment_flag','frozen_flag',
                  'Vector 8500','Vector 8500, 8600MT','X4 7300','X4 7300 ADE','X4 7500','other'
             ]]
y = log_df['temp_alarm_flag']

scaler = StandardScaler()
X = scaler.fit_transform(X)

# X = PolynomialFeatures(degree=2,interaction_only=True).fit_transform(X)

# COMMAND ----------

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# COMMAND ----------

#quite agnostic to regularization
cv = KFold(n_splits=3, random_state=1, shuffle=True)
for C in [.0001,.001,.01,.1,.25,1,10,100,500,1000]:
    model = LogisticRegression(penalty='l2',C=C)
    scores = cross_val_score(model, X_train, y_train, scoring='roc_auc', cv=cv, n_jobs=-1)
    print(C)
    print('mean neg log loss:',np.mean(scores))

# COMMAND ----------

model = LogisticRegression(penalty='l2')
model.fit(X_train,y_train)
proba_preds = model.predict_proba(X_test)

# COMMAND ----------

###CREATE PRICING MATRIX###

from collections import defaultdict
matrix_dict = defaultdict()
matrix_dict['model'] = []
matrix_dict['ambient_temp_max'] = []
matrix_dict['switch_on_hours'] = []
matrix_dict['shipment_flag'] = []
matrix_dict['frozen_flag'] = []
for model_type in ['Vector 8500','Vector 8500, 8600MT','X4 7300','X4 7300 ADE','X4 7500','other']:
    for at_max in range(-10,55,5):
        for sw_hours in range(0,10000,500):
            for shipment_flag in [0,1]:
                for frozen_flag in [0,1]:
                    matrix_dict['model'].append(model_type)
                    matrix_dict['ambient_temp_max'].append(at_max)
                    matrix_dict['switch_on_hours'].append(sw_hours)
                    matrix_dict['shipment_flag'].append(shipment_flag)
                    matrix_dict['frozen_flag'].append(frozen_flag)
                    

# COMMAND ----------

matrix_dict['prob'] = []
for n in range(len(matrix_dict['model'])):
    features = [matrix_dict['ambient_temp_max'][n],
                matrix_dict['switch_on_hours'][n],
                matrix_dict['shipment_flag'][n],
                matrix_dict['frozen_flag'][n]
               ]
    if matrix_dict['model'][n] == 'Vector 8500':
        model_features = [1,0,0,0,0,0]
    elif matrix_dict['model'][n] == 'Vector 8500, 8600MT':
        model_features = [0,1,0,0,0,0]
    elif matrix_dict['model'][n] == 'X4 7300':
        model_features = [0,0,1,0,0,0]
    elif matrix_dict['model'][n] == 'X4 7300 ADE':
        model_features = [0,0,0,1,0,0]
    elif matrix_dict['model'][n] == 'X4 7500':
        model_features = [0,0,0,0,1,0]
    elif matrix_dict['model'][n] == 'other':
        model_features = [0,0,0,0,0,1]
        
    features = features+model_features
    
    features = scaler.transform([features])
    
    matrix_dict['prob'].append(model.predict_proba([features][0])[0,1])
    

# COMMAND ----------

matrix_df = pd.DataFrame.from_dict(matrix_dict)

# COMMAND ----------

matrix_df = matrix_df.replace({'Vector 8500':'Vector 8500MT','Vector 8500, 8600MT':'Vector 8500'})

# COMMAND ----------

matrix_df

# COMMAND ----------

matrix_df[matrix_df.model == 'Vector 8500'].prob.describe()

# COMMAND ----------

#save it
matrix_df.to_csv('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/am_pricing_matrix.csv')

# COMMAND ----------

###MOCK PRICING###
#company 1: phi, mostly old vector multi temps
comp1_df = pd.DataFrame(columns=cols)

# miami_highs = [24.6,25.7,27,28.7,30.4,31.8,32.6,32.6,31.7,29.9,27.4,25.7]
phi_highs = [5.2,6.8,11.6,18.2,23.6,28.4,31,29.9,26.1,19.6,13.3,7.8]

x4_rows = [[high, 20000, 1, 1, 0,0,1,0,0,0] for high in phi_highs]
vector_rows = [[high, 20000, 1, 1, 1,0,0,0,0,0] for high in phi_highs]

for row in x4_rows:
    comp1_df.loc[len(comp1_df)] = row
    comp1_df.loc[len(comp1_df)] = row
    comp1_df.loc[len(comp1_df)] = row
    
for row in vector_rows:
    comp1_df.loc[len(comp1_df)] = row
    comp1_df.loc[len(comp1_df)] = row
    comp1_df.loc[len(comp1_df)] = row
    comp1_df.loc[len(comp1_df)] = row
    comp1_df.loc[len(comp1_df)] = row
    comp1_df.loc[len(comp1_df)] = row
    comp1_df.loc[len(comp1_df)] = row
    comp1_df.loc[len(comp1_df)] = row
    comp1_df.loc[len(comp1_df)] = row
    
comp1_X = scaler.transform(comp1_df)
comp1_preds = model.predict_proba(comp1_X)
comp1_preds[:,1].mean()


# COMMAND ----------

comp1_df_adj = pd.DataFrame(columns=cols)

x4_rows = [[high, 20000, 1, 1, 0,0,1,0,0,0] for high in phi_highs]
new_vector_rows = [[high, 1000, 1, 1, 0,0,0,0,1,0] for high in phi_highs]

for row in x4_rows:
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    
for row in new_vector_rows:
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row

comp1_adj_X = scaler.transform(comp1_df_adj)
comp1_adj_preds = model.predict_proba(comp1_adj_X)
comp1_adj_preds[:,1].mean()

# COMMAND ----------

comp1_df_adj = pd.DataFrame(columns=cols)

x4_rows = [[27.04, 20000, .5, .5, 0,0,1,0,0,0] for high in phi_highs]
new_vector_rows = [[27.04, 20000, .5, .5, 1,0,0,0,0,0] for high in phi_highs]

for row in x4_rows:
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    
for row in new_vector_rows:
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    comp1_df_adj.loc[len(comp1_df_adj)] = row
    
comp1_adj_X = scaler.transform(comp1_df_adj)
comp1_adj_preds = model.predict_proba(comp1_adj_X)
comp1_adj_preds[:,1].mean()

# COMMAND ----------

#company 2: minn, mostly newer 7300s and 7500s doing fresh storage
comp2_df = pd.DataFrame(columns=cols)

minn_highs = [-4.7,-1.9,5.4,13.7,20.7,26.1,28.6,28.6,27.1,22.7,14.5,5.5,-1.8]

x45_rows = [[high, 2000, 1, 1, 0,0,0,0,1,0] for high in minn_highs]
x43_rows = [[high, 2000, 1, 0, 0,0,1,0,0,0] for high in minn_highs]

for row in x45_rows:
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    
for row in x43_rows:
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    
comp2_X = scaler.transform(comp2_df)
comp2_preds = model.predict_proba(comp2_X)
comp2_preds[:,1].mean()

# COMMAND ----------

#now do the comparisons
comp2_df = pd.DataFrame(columns=cols)

minn_highs = [-4.7,-1.9,5.4,13.7,20.7,26.1,28.6,28.6,27.1,22.7,14.5,5.5,-1.8]

x45_rows = [[27.04, 6623.358, 1, 1, 0,0,0,0,0,0] for high in minn_highs]
x43_rows = [[27.04, 6623.358, 1, 0, 0,0,0,0,0,0] for high in minn_highs]

for row in x45_rows:
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    
for row in x43_rows:
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    comp2_df.loc[len(comp2_df)] = row
    
comp2_X = scaler.transform(comp2_df)
comp2_preds = model.predict_proba(comp2_X)
comp2_preds[:,1].mean()

# COMMAND ----------

#load in fleed mapping
spark_mapping = sqlContext.sql(
    '''
    select *
    from tp_carrier_bronze.amcstl_fleet_to_asset_data_20220110
    '''
)
mapping = spark_mapping.toPandas()

# COMMAND ----------

mapping.FleetName.value_counts().head(10)

# COMMAND ----------

fl_mapping = mapping[mapping.FleetName == 'Florida Beauty']
fl_log_df = log_df[log_df.AssetName.isin(fl_mapping.AssetName.unique())]

# COMMAND ----------

fl_log_df[['frozen_flag','shipment_flag']].value_counts()

# COMMAND ----------

fl_log_df.temp_alarm_flag.mean()

# COMMAND ----------

asset_agged = fl_log_df.groupby('AssetName',as_index=False).agg({
    'ship_id':'count',
    'model':lambda x:x.values[-1],
    'AmbientTemp_max':'mean',
    'SwitchOnHours':lambda x:x.values[-1],
    'Vector 8500':'mean',
    'Vector 8500, 8600MT':'mean',
    'X4 7300':'mean',
    'X4 7300 ADE':'mean',
    'X4 7500':'mean',
    'other':'mean',
    'shipment_flag':'mean',
    'frozen_flag':'mean'
})


# COMMAND ----------

asset_agged.groupby('model',as_index=False).agg({
    'ship_id':'mean',
    'AmbientTemp_max':'mean',
    'SwitchOnHours':'mean'
})

# COMMAND ----------

print((fl_log_df[['model','shipment_flag','frozen_flag']].value_counts()/len(fl_log_df))*1000)

# COMMAND ----------

fl_df = pd.DataFrame(columns=cols)

vec_sh_fresh_row = [29.584296, 5560.854779, 1, 0, 0,1,0,0,0,0]
vec_sh_froz_row = [29.584296, 5560.854779, 1, 1, 0,1,0,0,0,0]
vec_st_fresh_row = [29.584296, 5560.854779, 0, 0, 0,1,0,0,0,0]
vec_st_froz_row = [29.584296, 5560.854779, 0, 1, 0,1,0,0,0,0]

x475_sh_fresh_row = [30.902471, 11969.177587, 1, 0, 0,0,0,0,1,0]
x475_sh_froz_row = [30.902471, 11969.177587, 1, 1, 0,0,0,0,1,0]
x475_st_fresh_row = [30.902471, 11969.177587, 0, 0, 0,0,0,0,1,0]
x475_st_froz_row = [30.902471, 11969.177587, 0, 1, 0,0,0,0,1,0]

x473_sh_fresh_row = [32.202864, 456.807143, 1, 0, 0,0,0,1,0,0]
x473_sh_froz_row = [32.202864, 456.807143, 1, 1, 0,0,0,1,0,0]
x473_st_fresh_row = [32.202864, 456.807143, 0, 0, 0,0,0,1,0,0]
x473_st_froz_row = [32.202864, 456.807143, 0, 1, 0,0,0,1,0,0]

for i in range(335):
    fl_df.loc[len(fl_df)] = vec_sh_fresh_row
for i in range(152):
    fl_df.loc[len(fl_df)] = vec_st_fresh_row   
for i in range(138):
    fl_df.loc[len(fl_df)] = vec_sh_froz_row 
for i in range(134):
    fl_df.loc[len(fl_df)] = x475_sh_fresh_row 
for i in range(89):
    fl_df.loc[len(fl_df)] = x475_st_fresh_row
for i in range(47):
    fl_df.loc[len(fl_df)] = x475_sh_froz_row
for i in range(44):
    fl_df.loc[len(fl_df)] = vec_st_froz_row
for i in range(19):
    fl_df.loc[len(fl_df)] = x475_st_froz_row
for i in range(14):
    fl_df.loc[len(fl_df)] = x473_sh_fresh_row
for i in range(11):
    fl_df.loc[len(fl_df)] = x473_sh_froz_row
for i in range(6):
    fl_df.loc[len(fl_df)] = x473_st_fresh_row
for i in range(5):
    fl_df.loc[len(fl_df)] = x473_st_froz_row


    
fl_X = scaler.transform(fl_df)
fl_preds = model.predict_proba(fl_X)
fl_preds[:,1].mean()

# COMMAND ----------

mapping.FleetName.value_counts().head(10)

# COMMAND ----------

db_mapping = mapping[mapping.FleetName == 'DB Schenker']
db_log_df = log_df[log_df.AssetName.isin(db_mapping.AssetName.unique())]

# COMMAND ----------

db_log_df.model_trim.value_counts()

# COMMAND ----------

db_log_df[['shipment_flag','frozen_flag']].value_counts()

# COMMAND ----------

db_log_df.SwitchOnHours.mean()

# COMMAND ----------

db_log_df.AmbientTemp_max.mean()

# COMMAND ----------

print((db_log_df[['model','shipment_flag','frozen_flag']].value_counts()/len(db_log_df))*100)

# COMMAND ----------

db_df = pd.DataFrame(columns=cols)

x4_sh_fresh_row = [29.692015209125476, 1273.90, 1, 0, 0,0,0,1,0,0]
x4_sh_froz_row = [29.692015209125476, 1273.90, 1, 1, 0,0,0,1,0,0]
x4_st_fresh_row = [29.692015209125476, 1273.90, 0, 0, 0,0,0,1,0,0]
x4_st_froz_row = [29.692015209125476, 1273.90, 0, 1, 0,0,0,1,0,0]

for i in range(41):
    db_df.loc[len(db_df)] = x4_sh_fresh_row
for i in range(25):
    db_df.loc[len(db_df)] = x4_st_froz_row
for i in range(22):
    db_df.loc[len(db_df)] = x4_st_fresh_row
for i in range(10):
    db_df.loc[len(db_df)] = x4_sh_froz_row


    
db_X = scaler.transform(db_df)
db_preds = model.predict_proba(db_X)
db_preds[:,1].mean()

# COMMAND ----------

spark_ts = sqlContext.sql(
    '''
    select *
    from tp_carrier_bronze.amcstl_2021_20220110
    where AssetName = '205323S'
    or AssetName = '205325S'
    or AssetName = '205326S'
    or AssetName = '205328S'
    or AssetName = '205341S'
    or AssetName = '205342S'
    or AssetName = '205343S'
    or AssetName = '205344S'
    or AssetName = '205345S'
    or AssetName = '205346S'
    or AssetName = '205347S'
    or AssetName = '205340S'
    '''
)
db_ts = spark_ts.toPandas()

# COMMAND ----------

db_ts.Latitude.describe()

# COMMAND ----------

db_ts.Longitude.describe()

# COMMAND ----------

db_log_df.temp_alarm_flag.mean()

# COMMAND ----------


