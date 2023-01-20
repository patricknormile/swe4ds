# Databricks notebook source
# MAGIC %md #General exploration of our device data
# MAGIC - Look for areas with rich context data that have potential insights for insurance / risk management.
# MAGIC - Use alarms in the data to indicate losses.

# COMMAND ----------

import pandas as pd
# Redo the query with one shipment per row
df = spark.sql("""
    select
    c.name as customer_name,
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
    polarity,
    severity,
    exc.exc_stop_date_time,
    exc.exc_start_date_time,
    exc.polarity_string
    from parsyl.prod_silver.shipment as shipment
    inner join parsyl.prod_silver.company c
        on shipment.company_id = c.id
    LEFT JOIN parsyl.prod_silver.shipment_device  AS shipment_device
        ON shipment_device.shipment_id = shipment.id
    left join parsyl.prod_silver.temp_excursion_insurance as exc
        ON shipment_device.device_id = exc.device_id
    LEFT JOIN parsyl.prod_silver.device_profile_shipment as device_profile_shipment
        ON shipment.id = device_profile_shipment.shipment_id
    where c.market='Cold Chain'
        and has_stopped=True
        and has_data=True
        and profile_type != 'test'
        and profile_type is not null
    """)
df = df.toPandas()

# COMMAND ----------

#Restrict to shipments that are longer than 30 min to exclude devices that are turned on and off in an office.
df['duration_min'] = (pd.to_datetime(df.end_date_time) - pd.to_datetime(df.start_date_time))/np.timedelta64(1, 'm')
df = df[df.duration_min>=30].copy()

# COMMAND ----------

df.head()

# COMMAND ----------

# MAGIC %md # Context Data

# COMMAND ----------

df.duration_days.hist(bins=20)

# COMMAND ----------

df.departure_month.hist(bins=12)

# COMMAND ----------

df.departure_year.astype(int).hist()

# COMMAND ----------

df.arrival_month.hist(bins=12)

# COMMAND ----------

df.arrival_year.hist()

# COMMAND ----------

df.origin_country.value_counts()

# COMMAND ----------

df.destination_country.value_counts()

# COMMAND ----------

# MAGIC %md ## Conveyance
# MAGIC Does this need to be consolidated? Seems like some of it is shipments moving from plane to truck but some of it may not be properly logged? <br>
# MAGIC Faith says conveyance_1 has 90% accuracy, conveyance_2 is only 70% and is not generally used for reporting.

# COMMAND ----------

df.conveyance_1.value_counts()

# COMMAND ----------

df.conveyance_2.value_counts()

# COMMAND ----------

print(f"No conveyance 1 but there is a conveyance 2 = {df[(df.conveyance_1.isna()) & (df.conveyance_2.notna())].shape[0]} records")
print(f"Both conveyance 1 and 2 = {df[(df.conveyance_1.notna()) & (df.conveyance_2.notna())].shape[0]} records")

# COMMAND ----------

# MAGIC %md ## Goods category
# MAGIC Which granularity should we choose? I think it depends. Should look at all three. <br>
# MAGIC I'm interested in findings about alarm rates, so I've decided to exclude shipments that don't have a goods category or don't have a valid profile type. Both of these are good indicaitons that the customer hasn't set up any alarms. <br>
# MAGIC BUT if I include those flags, then the alarm fraction per shipments for all customers goes way up. Seems like every time there's a profile set up, there's an alarm.

# COMMAND ----------

df.goods.value_counts()[0:15]

# COMMAND ----------

df.goods_category_cleaned.value_counts()

# COMMAND ----------

df.profile_type.value_counts()

# COMMAND ----------

# MAGIC %md #Excursions
# MAGIC Elapsed excursion days has some that are ~ 2 years, mostly from customer=Niceland. Not sure what this means.

# COMMAND ----------

# True = high temp alarm, false = low temp alarm
df.polarity.value_counts()

# COMMAND ----------

# 0 = excursion, 1= warning, 0 = alarm. Not all companies use warning.
df.severity.value_counts()

# COMMAND ----------

import pandas as pd
import numpy as np
df['elapsed_exc_hr'] = (pd.to_datetime(df.exc_stop_date_time) - pd.to_datetime(df.exc_start_date_time))/ np.timedelta64(1, 'h')

# COMMAND ----------

df.elapsed_exc_hr.hist(bins=20)

# COMMAND ----------

df.polarity_string.value_counts()

# COMMAND ----------

# MAGIC %md ## Customers with no alarms
# MAGIC Faith also said that generally customers have at least some shipments with alarms. Just because they have a profile type selected doesn't mean that they've set up alarms. E.g., Cargill only uses our humidity sensors. Therefore it stands to reason that customers with no alarms are suspect and should be excluded. Look into this a bit more.

# COMMAND ----------

alarms = df.loc[df.severity==0, ['customer_name','shipment_id']].groupby('customer_name').nunique().reset_index().rename(columns={'shipment_id':"n_alarms"})
customers = df[['customer_name','shipment_id']].groupby('customer_name').nunique().reset_index().rename(columns={'shipment_id':'n_shipments'})
customers = customers.merge(alarms,on='customer_name',how='left')
customers['frac_alarms'] = customers.n_alarms / customers.n_shipments

# COMMAND ----------

customers

# COMMAND ----------

print(customers.frac_alarms.describe())
customers.frac_alarms.hist()

# COMMAND ----------

customers.n_shipments.hist(bins=20)

# COMMAND ----------

customers[customers.frac_alarms == 1]

# COMMAND ----------



# COMMAND ----------

# MAGIC %md # Correlation with Alarms

# COMMAND ----------

# Redo the query with one shipment per row
df = spark.sql("""
    with alarms as (select
	max(severity) as severity,
	shipment_id,
    device_id
    from parsyl.prod_silver.temp_excursion_insurance
    where severity==0
	group by shipment_id, device_id
),
device as (select
    A.shipment_id,
	company_market,
	max(profile_type) as profile_type,
    max(severity) as severity,
	count(distinct A.id) as num_device
	from parsyl.prod_silver.device_profile_shipment as A
    left join alarms B
		on A.device_id = B.device_id
		and A.shipment_id = B.shipment_id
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
    device.severity
    from parsyl.prod_silver.shipment as shipment
    LEFT JOIN device as device
    		on device.shipment_id = shipment.id
    where company_market='Cold Chain'
        and has_stopped=True
        and has_data=True
        and profile_type != 'test'
        and profile_type is not null
        -- exclude shipments with multiple devices. These are legitimate but it could bias the dataset because these will have the same shipment overall characteristics.
        and num_device=1
    """)
df = df.toPandas()

# COMMAND ----------

assert df.drop_duplicates(subset=['shipment_id']).shape==df.shape

# COMMAND ----------

df.shape

# COMMAND ----------

df['alarm'] = 0
df.loc[df.severity==0, 'alarm'] = 1

# COMMAND ----------

df.alarm.value_counts()

# COMMAND ----------

#Shorten goods category
df['goods_cat'] = df.goods_category_cleaned
df.loc[~df.goods_cat.isin(['Seafood','Unknown','Frozen Seafood','Produce','Dairy','Fresh Seafood']), 'goods_cat'] = 'Other'

# COMMAND ----------

# One hot encode categorical features
cols = ['conveyance_1','goods_cat','profile_type']
df[cols] = df[cols].fillna('Unknown')
df_onehot = df.reset_index()
for c in cols:
    onehot = pd.get_dummies(df_onehot[c], prefix=c)
    df_onehot = df_onehot.join(onehot)

# COMMAND ----------

import seaborn as sns
import matplotlib.pyplot as plt

fig,ax = plt.subplots(figsize=(10,10))
sns.heatmap(df_onehot.corr(),ax=ax)

# COMMAND ----------

# MAGIC %md Ocean Marine correlation with duration

# COMMAND ----------

pd.options.display.max_columns = 200
df_onehot.corr()

# COMMAND ----------

# MAGIC %md Correlations with departure_year, arrival_year, conveyance_air, conveyance_truck, goods_cat_other, goods_cat_seafood. Need further tests to confirm since these are pretty low correlations.

# COMMAND ----------

# MAGIC %md ## Chi-sq test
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

# MAGIC %md ## Monte Carlo estimation
# MAGIC Calculate the occurance rate for random subsamples of each categorical variable, split by alarm value. Compute confidence intervals for those random trials

# COMMAND ----------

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
results_alarm = {}
results_noalarm = {}
for c in columns:
    results_alarm[c] = []
    results_noalarm[c] = []


# Monte Carlo
for i in range(trials):
    df_sample = df_onehot.sample(sample_size)
    df_alarm = df_sample[df_sample.alarm==1].copy()
    df_noalarm = df_sample[df_sample.alarm==0].copy()
    for c in columns:
        #Fraction of alarm and no alarm population that have this variable
        results_alarm[c].append(df_alarm[df_alarm[c]==1].shape[0]/df_alarm.shape[0])
        results_noalarm[c].append(df_noalarm[df_noalarm[c]==1].shape[0]/df_noalarm.shape[0])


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
    if significant:
        print("\t Difference is significant")
    else:
        print("\t Difference is NOT significant")
    print("")


# COMMAND ----------



# COMMAND ----------

# MAGIC %md Monte Carlo overall agrees with the Chi-sq test. One things that are not significant are profile_type_live, goods_cat_Unknown, goods_cat_Dairy, conveyance_1_air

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
# MAGIC - Predictive model isn't very good at predicting no alarms but is good at predicting alarms. Makes sense because no alarms is the minority class.
# MAGIC   - Even downsampling doesn't produce a significant change.
# MAGIC - Sample size is too large for chi-sq to likely be correct. Performed a monte carlo simulation instead and it gives similar results - splitting by alarm actually produces significant differences in the features!
# MAGIC - Model conclusions:
# MAGIC   - Alarms are more likely for trucks, departure in later months, arrival year more recent, profile type frozen, ocean marine conveyance, departure year more recent.
# MAGIC - Monte Carlo conclusions:
# MAGIC   - Alarms have higher occurances of ocean marine,  truck, frozen seafood (slight), other cat, produce (slight),  fresh profile, frozen profile
# MAGIC - In general - a pretty good agreement between the model and monte carlo simulation!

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


