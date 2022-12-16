# Databricks notebook source
# MAGIC %md # Refine the work in <a href="$./01-EDA">01-EDA</a> based on feedback
# MAGIC - Remove alarms in the first 10 mintues of a shipment
# MAGIC - Can we create our own better alarms by defining our own range of acceptable temperatures for a specific commodity?
# MAGIC - Instead of alarm as a boolean, use fraction of shipment time in excursion.
# MAGIC - Re-sample dataset so that each company is more evenly represented to remove the confounding influence of some companies having stricter temp bands or better shipping practices than others.

# COMMAND ----------

# Redo the query with one shipment per row
df = spark.sql("""
with alarms as (select
	severity,
	(bigint(exc_stop_date_time) - bigint(exc_start_date_time))/60 as exc_time_min,
	shipment_id
  from prod_silver.temp_excursion_insurance as A
  inner join prod_silver.shipment as B
  	on A.shipment_id = B.id
  where severity=0
  -- exclude alarms from first 10 min of shipment
  and A.exc_start_date_time > B.start_date_time + make_dt_interval(0,0,10)
),
summed_alarms as (select
    max(severity) as severity,
    sum(exc_time_min) as exc_time_min,
    shipment_id
    from alarms
    group by shipment_id
),
device as (select
    A.shipment_id,
	company_market,
	max(profile_type) as profile_type,
	count(distinct id) as num_device
	from prod_silver.device_profile_shipment as A
	group by A.shipment_id,  company_market
 )

select 
    shipment.company_name as customer_name,
    shipment.id as shipment_id,
    -- filter out bad durations including shipments that happened in the future.
    case when duration_days < 0 
        or departure_year>year(getdate())
        or arrival_year>year(getdate())
        then null
        else duration_days end as duration_days, 
    start_date_time,
    end_date_time,
    goods,  
    goods_category_cleaned, 
    profile_type,
    case when departure_year=1970 or departure_year>year(getdate()) then null
        else departure_month end as departure_month,
    case when departure_year=1970 or departure_year>year(getdate()) then null
        else departure_year end as departure_year,
    case when arrival_year=1970 or arrival_year>year(getdate()) then null
        else arrival_month end as arrival_month,
    case when arrival_year=1970 or arrival_year>year(getdate()) then null
        else arrival_year end as arrival_year,
    case when origin_country='No Origin Recorded' then null
        else shipment.origin_country end as origin_country, 
    case when destination_country='No Destination Recorded' then null
        else shipment.destination_country end as destination_country,
    case when conveyance_1='old' then null
        else conveyance_1 end as conveyance_1, 
    case when conveyance_2='old' then null
        else conveyance_2 end as conveyance_2,
    severity,
    exc_time_min
    from prod_silver.shipment as shipment
    LEFT JOIN device as device
    		on device.shipment_id = shipment.id
    LEFT JOIN summed_alarms
            on summed_alarms.shipment_id = shipment.id
    where company_market='Cold Chain' 
        and has_stopped=True
        and has_data=True
        and profile_type != 'test'
        and profile_type is not null
        -- exclude shipments with multiple devices. These are legitimate but it could bias the dataset because these will have the same shipment overall characteristics.
        and num_device=1
    """)
df = df.toPandas()
assert df.drop_duplicates(subset=['shipment_id']).shape==df.shape

# COMMAND ----------

# MAGIC %md ## Elapsed Alarm Time 
# MAGIC It'd be better to use this instead of a boolean since it gives more information about the alarm. However, there are sometimes multiple overlapping alarms per shipment. In that case, it doesn't work to sum the time per alarm for the entire shipment because some time is counted more than once.

# COMMAND ----------

#Create alarm boolean
df['alarm'] = 0
df.loc[df.severity==0, 'alarm'] = 1
df.alarm.value_counts()

# COMMAND ----------

df[df.exc_time_min>df.duration_days*24*60]

# COMMAND ----------

df.exc_time_min.hist(bins=20)

# COMMAND ----------

# MAGIC %md ## Normalize over customers
# MAGIC Don't want to overrepresent customers with a lot of shipments because this could bias the dataset to detecting other confounding variables that are not present in the dataset. E.g., maybe Restaurant Depot ships only by truck and has really good handling practices. Then it would appear that trucks have lower alarms even though it's actually because of Restaurant Depot.

# COMMAND ----------

df.customer_name.value_counts()[0:20]

# COMMAND ----------

# Keep full samples of smaller customers, then add in n from each of the bigger customers.
import pandas as pd
n = 50
n_shipments = df.groupby("customer_name").count().reset_index()
small_customers = n_shipments[n_shipments.shipment_id<=n].customer_name.to_list()
df_small = df[df.customer_name.isin(small_customers)].copy()
df_large = df[~df.customer_name.isin(small_customers)].copy()
df = pd.concat([df_large.groupby("customer_name").sample(n=50, random_state=29),df_small])

# COMMAND ----------

df.customer_name.value_counts()[0:20]

# COMMAND ----------

# MAGIC %md ## One Hot Encode

# COMMAND ----------

#Shorten goods category
df['goods_cat'] = df.goods_category_cleaned
df.loc[~df.goods_cat.isin(['Seafood','Unknown','Frozen Seafood','Produce','Dairy','Fresh Seafood']), 'goods_cat'] = 'Other'

# One hot encode categorical features
import pandas as pd
cols = ['conveyance_1','goods_cat','profile_type']
df[cols] = df[cols].fillna('Unknown')
df_onehot = df.reset_index()
for c in cols:
    onehot = pd.get_dummies(df_onehot[c], prefix=c)
    df_onehot = df_onehot.join(onehot)

# COMMAND ----------

# MAGIC %md # Correlation

# COMMAND ----------

import seaborn as sns
import matplotlib.pyplot as plt

fig,ax = plt.subplots(figsize=(10,10))
sns.heatmap(df_onehot.drop(columns=['index','severity']).corr(),ax=ax)

# COMMAND ----------

pd.options.display.max_columns = 200
df_onehot.corr()

# COMMAND ----------

# MAGIC %md Correlations with departure_year, arrival_year, conveyance_ocean_marine, goods_cat_frozenseafood, profile_type_frozen. Need further tests to confirm since these are pretty low correlations. <br>
# MAGIC There are also a fair number of correlations between goods_cat, conveyange, and profile_type. Makes sense - most seafood is frozen and comes by boat, for example.

# COMMAND ----------

# There appears to be a correlation between duration and ocean conveyance. Look into in more detail:
df_onehot[['duration_days','conveyance_1_ocean marine']].hist(column='duration_days',by='conveyance_1_ocean marine',sharex=True,sharey=True,density=True, bins=20)

# COMMAND ----------

# HO = Are these two distributions the same? Answer: No
from scipy.stats import ks_2samp
ks_2samp(df_onehot[df_onehot['conveyance_1_ocean marine']==1].duration_days,df_onehot[df_onehot['conveyance_1_ocean marine']==0].duration_days)

# COMMAND ----------

# MAGIC %md # Chi-sq test
# MAGIC For categorical variables.
# MAGIC H0 = the number of alarms is independent of the categorical variable.

# COMMAND ----------

from scipy.stats import chi2_contingency 
categories = ['conveyance_1', 'goods_cat', 'goods_category_cleaned',
       'profile_type', 'departure_month', 'departure_year', 'arrival_month',
       'arrival_year', 'origin_country', 'destination_country']
for c in categories:
    freqs = pd.crosstab(df_onehot.alarm,df_onehot[c])
    print(f"------ Category = {c} ------")
    print(freqs)
    results = chi2_contingency(freqs)
    print(f"P-value = {results[1]}, dof = {results[2]}")
    print("")

# COMMAND ----------

# MAGIC %md This is likely not a very useful test because the sample size is large. Therefore, very small p-values are expected.

# COMMAND ----------

# MAGIC %md # Monte Carlo estimation
# MAGIC Calculate the occurance rate for random subsamples of each categorical variable, split by alarm value. Compute confidence intervals for those random trials

# COMMAND ----------

import numpy as np
trials = 500
sample_size = 500
columns = [ 'conveyance_1_Unknown',
       'conveyance_1_air', 'conveyance_1_boat', 'conveyance_1_ocean marine',
       'conveyance_1_ocean marine fast boat', 'conveyance_1_truck',
       'goods_cat_Dairy', 'goods_cat_Fresh Seafood',
       'goods_cat_Frozen Seafood', 'goods_cat_Other', 'goods_cat_Produce',
       'goods_cat_Seafood', 'goods_cat_Unknown', 'profile_type_ambient',
       'profile_type_fresh', 'profile_type_frozen', 'profile_type_live',
       'profile_type_vaccine']
    
    
# Monte Carlo
def monte_carlo(columns,split_col,trials):
    results_alarm = {}
    results_noalarm = {}
    for c in columns:
        results_alarm[c] = []
        results_noalarm[c] = []
    for i in range(trials):
        df_sample = df_onehot.sample(sample_size)
        df_alarm = df_sample[df_sample[split_col]==1].copy()
        df_noalarm = df_sample[df_sample[split_col]==0].copy()
        for c in columns:
            #Fraction of alarm and no alarm population that have this variable
            results_alarm[c].append(df_alarm[df_alarm[c]==1].shape[0]/df_alarm.shape[0])
            results_noalarm[c].append(df_noalarm[df_noalarm[c]==1].shape[0]/df_noalarm.shape[0])
    return results_alarm,results_noalarm

results_alarm, results_noalarm = monte_carlo(columns,'alarm',trials)

def overlap(start1, end1, start2, end2):
    """how much does the range (start1, end1) overlap with (start2, end2)"""
    if start1 == np.nan or end1 == np.nan or start2 == np.nan or end2 == np.nan:
        return 0
    else:
        return max(max((end2-start1), 0) - max((end2-end1), 0) - max((start2-start1), 0), 0)

# Calculate confidence interval for each category's rate
import scipy.stats as st
for c in columns:
    data_alarm = results_alarm[c]
    data_noalarm = results_noalarm[c]
    with_alarm = st.t.interval(alpha=0.999, df=len(data_alarm)-1, loc=np.mean(data_alarm), scale=st.sem(data_alarm)) 
    median_alarm = np.median(data_alarm)
    without_alarm = st.t.interval(alpha=0.999, df=len(data_noalarm)-1, loc=np.mean(data_noalarm), scale=st.sem(data_noalarm)) 
    median_noalarm = np.median(data_noalarm)
    # Do confidence intervals overlap
    significant = overlap(with_alarm[0],with_alarm[1],without_alarm[0],without_alarm[1]) == 0
    print(f"{c}:")
    print(f"\t Alarms : median = {median_alarm}, 99% confidence = {with_alarm}")
    print(f"\t No Alarms : median = {median_noalarm}, 99% confidence = {without_alarm}")
    print(f"\t Difference in medians = {abs(median_alarm - median_noalarm)}")
    if significant:
        print("\t Difference is significant")
    else:
        print("\t Difference is NOT significant")
    print("")
    

# COMMAND ----------

# MAGIC %md Monte Carlo overall agrees with the Chi-sq test. Only things that are not significant are profile_type_live, goods_cat_produce, goods_cat_fresh seafood, conveyance_boat. <br>
# MAGIC Biggest differences = conveyance_ocean marine (more alarms), profile_fresh (fewer alarms), profile_frozen (more alarms)

# COMMAND ----------

# Also do a chi-sq test for ocean marine:
c = 'duration_days'
split_col = 'conveyance_1_ocean marine'
results_yes = []
results_no = []
    
for i in range(trials):
    df_sample = df_onehot.sample(sample_size)
    df_yes  = df_sample[df_sample[split_col]==1].copy()
    df_no = df_sample[df_sample[split_col]==0].copy()
    #Median duration
    results_yes.append(np.median(df_yes[[c]]))
    results_no.append(np.median(df_no[[c]]))
    

yes = st.t.interval(alpha=0.999, df=len(results_yes)-1, loc=np.mean(results_yes), scale=st.sem(results_yes)) 
median_yes = np.median(results_yes)
no = st.t.interval(alpha=0.999, df=len(results_no)-1, loc=np.mean(results_no), scale=st.sem(results_no)) 
median_no = np.median(results_no)

print(f"{c}:")
print(f"\t Yes {split_col}: median = {median_yes}, 99% confidence = {yes}")
print(f"\t No {split_col}: median = {median_no}, 99% confidence = {no}")
print(f"\t Difference in medians = {abs(median_yes - median_no)}")

# COMMAND ----------

# MAGIC %md Confirmed: The duration of voyages in days for ocean marine is much longer than for other conveyance methods.

# COMMAND ----------

df[df.conveyance_1=='ocean marine'].customer_name.value_counts()

# COMMAND ----------

df[df.conveyance_1=='ocean marine'].goods_cat.value_counts()

# COMMAND ----------

df[df.conveyance_1=='ocean marine'].profile_type.value_counts()

# COMMAND ----------

# MAGIC %md # Simple Predictive Model

# COMMAND ----------

df_onehot.alarm.value_counts()

# COMMAND ----------

# MAGIC %md Exclude excursions in first 10 minutes

# COMMAND ----------

from sklearn.model_selection import train_test_split
from sklearn.utils import resample
df_model = df_onehot[['shipment_id','duration_days', 'departure_month', 'departure_year', 'arrival_month',
       'arrival_year', 'conveyance_1_Unknown',
       'conveyance_1_air', 'conveyance_1_boat', 'conveyance_1_ocean marine',
       'conveyance_1_ocean marine fast boat', 'conveyance_1_truck',
       'goods_cat_Dairy', 'goods_cat_Fresh Seafood',
       'goods_cat_Frozen Seafood', 'goods_cat_Other', 'goods_cat_Produce',
       'goods_cat_Seafood', 'goods_cat_Unknown', 'profile_type_ambient',
       'profile_type_fresh', 'profile_type_frozen', 'profile_type_live',
       'profile_type_vaccine','alarm']].copy()
df_train, df_test = train_test_split(df_model,test_size=.1,random_state=29)
train_col = ['duration_days', 'departure_month', 'departure_year', 'arrival_month',
       'arrival_year', 'conveyance_1_Unknown',
       'conveyance_1_air', 'conveyance_1_boat', 'conveyance_1_ocean marine',
       'conveyance_1_ocean marine fast boat', 'conveyance_1_truck',
       'goods_cat_Dairy', 'goods_cat_Fresh Seafood',
       'goods_cat_Frozen Seafood', 'goods_cat_Other', 'goods_cat_Produce',
       'goods_cat_Seafood', 'goods_cat_Unknown', 'profile_type_ambient',
       'profile_type_fresh', 'profile_type_frozen', 'profile_type_live',
       'profile_type_vaccine']

#Downsample in training set
df_train_maj = df_train[df_train.alarm==1].copy()
df_train_min = df_train[df_train.alarm==0].copy()
df_train_maj = resample(df_train_maj, 
                                 replace=False,    
                                 n_samples=df_train_min.shape[0])
df_train = pd.concat([df_train_maj,df_train_min])

X_train = df_train[train_col].copy()
y_train = df_train[['alarm']].copy()
X_test = df_test[train_col].copy()
y_test = df_test[['alarm']].copy()

# COMMAND ----------

print(y_train.value_counts())
print(y_test.value_counts())

# COMMAND ----------

from xgboost import XGBClassifier
model = XGBClassifier(n_estimators = 50, use_label_encoder=False, verbosity=2)
model.fit(X_train,y_train)

# COMMAND ----------

from sklearn.metrics import f1_score, roc_curve, classification_report
y_pred = model.predict(X_test)
print(classification_report(y_test,y_pred))

# COMMAND ----------

# MAGIC %md ## Feature Importances

# COMMAND ----------

import shap
explainer = shap.Explainer(model)
shap_values = explainer(X_test)
shap.plots.beeswarm(shap_values)

# COMMAND ----------

# MAGIC %md 
# MAGIC - Customer influence on these features?
# MAGIC - Look at specific commodity, apply our own internal alarm. Not dependent on customer's custom product profiles.
# MAGIC - target variable to fraction out of spec time.
# MAGIC - balance by customer

# COMMAND ----------

# MAGIC %md # Conclusions
# MAGIC - Model performs pretty well. Balancing over companies and removing alarms that are within first 10 minutes of shipment helped balance the dataset a lot and lead to better F1 in the minority class.
# MAGIC - Sample size is too large for chi-sq to likely be correct. Performed a monte carlo simulation instead and it gives similar results - splitting by alarm actually produces significant differences in the features!
# MAGIC - Model conclusions:
# MAGIC   - Alarms are more likely for trucks, departure in later months, arrival year more recent, profile type frozen, ocean marine conveyance, departure year more recent.
# MAGIC - Monte Carlo conclusions:
# MAGIC   - Alarms have higher occurances in conveyance_ocean marine and profile_frozen. Less alarms in profile_fresh
# MAGIC - In general - a pretty good agreement between the model and monte carlo simulation!
# MAGIC   - Only major difference is for trucks. It is significant in the monte carlo but isn't a big standout.
# MAGIC - I have some concerns about the heavy correlations between conveyance, profile_type, and goods_cat. It makes it harder to truly understand the feature importances. I should look into this more.

# COMMAND ----------

# MAGIC %md # Visualizations

# COMMAND ----------

df['alarm_label']  = 'No Alarm'
df.loc[df.alarm==1,'alarm_label'] = 'Alarm'
axes = df[df.conveyance_1.isin(['truck','air','ocean marine', 'Unknown'])].hist(column='conveyance_1', by='alarm_label',figsize=(10,5), sharex=True, sharey=True, xlabelsize=12,ylabelsize=15, density=True)
axes[0].set_ylabel('Density of Shipments')
axes[0].set_xlabel("Conveyance")
axes[1].set_xlabel("Conveyance")

# COMMAND ----------

axes = df.hist(column='profile_type', by='alarm_label',figsize=(10,5), sharex=True, xlabelsize=12,ylabelsize=15, sharey=True, density=True)
axes[0].set_ylabel('Density of Shipments')
axes[0].set_xlabel('Profile Type')
axes[1].set_xlabel('Profile Type')

# COMMAND ----------

axes = df.hist(column='arrival_year', by='alarm_label',figsize=(10,5), sharex=True, xlabelsize=12,ylabelsize=15, sharey=True, density=True)
axes[0].set_ylabel('Density of Shipments')
axes[0].set_xlabel('Arrival Year')
axes[1].set_xlabel('Arrival Year')

# COMMAND ----------

# Difference in duration of shipments for ocean marine vs not
df_plot = df_onehot[df_onehot.duration_days<250].copy()
axes = df_plot[['duration_days','conveyance_1_ocean marine']].hist(column='duration_days',by='conveyance_1_ocean marine',sharex=True,sharey=True,density=True, bins=20, figsize=(10,5))
axes[0].set_ylabel('Density of Shipments')
axes[0].set_xlabel('Duration (days)')
axes[1].set_xlabel('Duration (days)')
axes[0].set_title('Conveyance NOT Ocean Marine')
axes[1].set_title('Conveyance is Ocean Marine')

# COMMAND ----------


