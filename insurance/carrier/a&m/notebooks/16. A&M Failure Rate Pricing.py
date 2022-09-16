# Databricks notebook source
# MAGIC %run "./A&M Config"

# COMMAND ----------

pat_df = spark.read.parquet(base_dbfs_path[5:] + '/carrier_pat_df_updt_may23').toPandas()

# COMMAND ----------

gf, sf = ['model_clean'], ['MechTempAlarm','LeadMechAlarm', 'NotLeadMechAlarm', 'ShutDownAlarm', 'TempAlarm'] 
def gbdf_func(df, gf, sf, aggs:list) : 
    gbdf = df[gf+sf].groupby(gf).agg(aggs)
    gbdf.columns = [x + '_' + y for y in sf for x in aggs]
    return gbdf

def gbdf_mean(df, gf, sf, aggs = ['mean','count']) :
    assert 'count' in aggs
    gbdf = gbdf_func(df, gf, sf, aggs)
    gbdf = gbdf[[aggs[i] + '_' + y for y in sf for i in range(len(aggs)-1)] + ['count_'+sf[0]]]
    gbdf.columns = [aggs[i] + '_' + y for y in sf for i in range(len(aggs)-1)] + ['count']
    return gbdf

gbdf = gbdf_mean(pat_df, gf, sf, )
gbdf

# COMMAND ----------

(gbdf['count'] * gbdf['mean_MechTempAlarm']).sum() / (gbdf['count'].sum()), (gbdf['count'] * gbdf['mean_ShutDownAlarm']).sum() / (gbdf['count'].sum())

# COMMAND ----------

pat_df.AssetName.value_counts()

# COMMAND ----------

pat_df.min_EventDateTimeUTC.agg(['min','max'])

# COMMAND ----------

alarm_counts = gbdf_mean(pat_df, ['AssetName', 'model_clean'], ['MechTempAlarm','ShutDownAlarm','length_hours'], ['mean','sum','count']).reset_index()
print(f"""

Segments             : {alarm_counts['count'].sum()}

Assets               : {alarm_counts['AssetName'].shape[0]}

Avg Segments         : {alarm_counts['count'].mean()}

Assets w/ 1 alarm    : {alarm_counts[alarm_counts['sum_MechTempAlarm'] == 1].shape[0]}

Assets w/ 2 + alarm  : {alarm_counts[alarm_counts['sum_MechTempAlarm'] > 1].shape[0]}

% of Assets w/ Alarm : {alarm_counts[alarm_counts['sum_MechTempAlarm'] > 0].shape[0] / alarm_counts.shape[0]}

""")

# COMMAND ----------

alarm_counts.sort_values('sum_MechTempAlarm',ascending=False).head(20)

# COMMAND ----------

def scatter(x, y, data) :     
    plt.figure(figsize=(10,3))
    ax = plt.subplot(111)
    sns.scatterplot(x=x,y=y,data=data, hue='model_clean', ax=ax)
    box = ax.get_position()
    ax.set_position([box.x0, box.y0, box.width * 0.8, box.height])
    ax.legend(loc='center left', bbox_to_anchor=(1, 0.5))
    plt.show()

scatter('sum_length_hours', 'sum_MechTempAlarm', alarm_counts)
scatter('count', 'sum_MechTempAlarm', alarm_counts)
scatter('mean_length_hours','sum_MechTempAlarm',alarm_counts)

# COMMAND ----------

model_stats = gbdf_mean(pat_df, ['model_clean'], ['length_hours','total_MechTempDuration_hours', 'MechTempAlarm'], ['sum','mean','std','count'])
model_stats

# COMMAND ----------

scatter('mean_length_hours','mean_MechTempAlarm', model_stats.reset_index())

# COMMAND ----------

time_df = gbdf_func(pat_df, ['AssetName','model_clean'],['min_EventDateTimeUTC'],['min','max','count'])
time_df['time_elapse'] = time_df.max_min_EventDateTimeUTC - time_df.min_min_EventDateTimeUTC
time_df

# COMMAND ----------

alarm_counts.merge(time_df.reset_index(), on = ['AssetName','model_clean'])

# COMMAND ----------

pat_df[pat_df['MechTempAlarm']==1]['total_MechTempDuration_hours'].hist(bins=100)

# COMMAND ----------

# MAGIC %md # Survival Analysis

# COMMAND ----------

from lifelines import KaplanMeierFitter 
from sksurv.nonparametric import kaplan_meier_estimator

flds = ['AssetName','min_EventDateTimeUTC','max_EventDateTimeUTC','start_SwitchOnHours','end_SwitchOnHours','length_hours','model_clean','start_SwitchOnHours_quartile',
       'length_quartile','MechTempAlarm','total_MechTempDuration_hours']

surv_df = pat_df[flds].set_index(['AssetName','min_EventDateTimeUTC']).sort_index()
surv_df['fail_track'] = surv_df.groupby([pd.Grouper(level='AssetName')])['MechTempAlarm'].cumsum()
surv_df['mechtempalarm2'] = np.where(np.logical_and(surv_df['total_MechTempDuration_hours'] > 12, surv_df['MechTempAlarm']==1),1,0)
surv_df['fail_track'] = surv_df.groupby([pd.Grouper(level='AssetName')])['mechtempalarm2'].cumsum()
surv_df['exclude'] = np.where((surv_df.groupby(pd.Grouper(level='AssetName'))['fail_track'].shift(1) > 0), 1, 0)
surv_df['min_EventDateTimeUTC'] = surv_df.index.get_level_values(1)
surv_df = surv_df.droplevel(1)
surv_df = surv_df[flds[1:] + ['fail_track', 'exclude', 'mechtempalarm2']]
surv_df = surv_df[surv_df['exclude'] == 0]
surv_df

# COMMAND ----------

survival_df = surv_df.groupby(pd.Grouper(level='AssetName')).\
    agg(mindate = pd.NamedAgg(column='min_EventDateTimeUTC', aggfunc='min'),
        maxdate = pd.NamedAgg(column='max_EventDateTimeUTC', aggfunc='max'),
        start_mech_age = pd.NamedAgg(column='start_SwitchOnHours', aggfunc='min'),
        end_mech_age = pd.NamedAgg(column='end_SwitchOnHours', aggfunc='max'),
        mean_length = pd.NamedAgg(column='length_hours', aggfunc='mean'),
        model = pd.NamedAgg(column='model_clean', aggfunc=lambda x : x[-1]),
        segments = pd.NamedAgg(column='min_EventDateTimeUTC', aggfunc='count'),
        failure = pd.NamedAgg(column='mechtempalarm2', aggfunc='max'),
        
       )
survival_df['time'] = survival_df['maxdate'] - survival_df['mindate']
survival_df

# COMMAND ----------

def survival_est_time(df, time) : 
    flds = ['AssetName','min_EventDateTimeUTC','max_EventDateTimeUTC','start_SwitchOnHours','end_SwitchOnHours','length_hours','model_clean','start_SwitchOnHours_quartile',
           'length_quartile','MechTempAlarm','total_MechTempDuration_hours']

    surv_df = df[flds].set_index(['AssetName','min_EventDateTimeUTC']).sort_index()
    surv_df['fail_track'] = surv_df.groupby([pd.Grouper(level='AssetName')])['MechTempAlarm'].cumsum()
    surv_df['mechtempalarm2'] = np.where(np.logical_and(surv_df['total_MechTempDuration_hours'] > time, surv_df['MechTempAlarm']==1),1,0)
    surv_df['fail_track'] = surv_df.groupby([pd.Grouper(level='AssetName')])['mechtempalarm2'].cumsum()
    surv_df['exclude'] = np.where((surv_df.groupby(pd.Grouper(level='AssetName'))['fail_track'].shift(1) > 0), 1, 0)
    surv_df['min_EventDateTimeUTC'] = surv_df.index.get_level_values(1)
    surv_df = surv_df.droplevel(1)
    surv_df = surv_df[flds[1:] + ['fail_track', 'exclude', 'mechtempalarm2']]
    surv_df = surv_df[surv_df['exclude'] == 0]
    survival_df = surv_df.groupby(pd.Grouper(level='AssetName')).\
        agg(mindate = pd.NamedAgg(column='min_EventDateTimeUTC', aggfunc='min'),
            maxdate = pd.NamedAgg(column='max_EventDateTimeUTC', aggfunc='max'),
            start_mech_age = pd.NamedAgg(column='start_SwitchOnHours', aggfunc='min'),
            end_mech_age = pd.NamedAgg(column='end_SwitchOnHours', aggfunc='max'),
            mean_length = pd.NamedAgg(column='length_hours', aggfunc='mean'),
            model = pd.NamedAgg(column='model_clean', aggfunc=lambda x : x[-1]),
            segments = pd.NamedAgg(column='min_EventDateTimeUTC', aggfunc='count'),
            failure = pd.NamedAgg(column='mechtempalarm2', aggfunc='max'),
           )
    survival_df['time'] = survival_df['maxdate'] - survival_df['mindate']
    kmf = KaplanMeierFitter()
    subdf = survival_df.copy()
    n = subdf.shape[0]
    time, failure = subdf['time'].dt.days, subdf['failure']
    kmf.fit(time, failure)
    year1_surv = kmf.predict(365)
    return year1_surv
def plot_survival_probs(pat_df) : 
    data = [(x, survival_est_time(pat_df, x)) for x in range(0, 18, 2)]
    by_time = pd.DataFrame(data, columns=['hours','survival'])
    by_time['failure'] = 1 - by_time['survival']
    fig, ax = plt.subplots()
    by_time.plot('hours','failure', ax=ax)
    ymax = by_time['failure'].max()*1.1
    for i,j in zip([*by_time['hours'].values], [*by_time['failure'].values]) :
        if i % 4 == 0 : 
            ax.annotate(repr(round(j,2)), xy=(i-0.5,j+0.005))
    ax.set_ylim((0,ymax))
    plt.legend(['failure 1year est'])
    ax.set_ylabel('prob. of event in year')
    plt.title('Likelihood of Mechanical Failure Event by Time Threshold')
    plt.show()
plot_survival_probs(pat_df)

# COMMAND ----------

kmf = KaplanMeierFitter()
subdf = survival_df[survival_df['model']=='Vector 8500']
n = subdf.shape[0]
time, failure = subdf['time'].dt.days, subdf['failure']
kmf.fit(time, failure)
kmf.predict(365)

# COMMAND ----------

# MAGIC %md ## Kaplan Meier Estimates

# COMMAND ----------

def kmf_fit_model(model) : 
    kmf = KaplanMeierFitter()
    if model != '' : 
        subdf = survival_df[survival_df['model']==model]
    else :
        subdf = survival_df.copy()
    n = subdf.shape[0]
    time, failure = subdf['time'].dt.days, subdf['failure']
    kmf.fit(time, failure)
    year1_surv = kmf.predict(365)
    hy_surv = kmf.predict(180)
    plt.figure(figsize=(8,4))
    kmf.plot()
    plt.title(f"Kaplan-Meier curve for {model} (n={n})\nExpected 1-year survival: {round(year1_surv,4)}\nExpected half year survival: {round(hy_surv,4)}")
    plt.show()
    
for model in [*survival_df.model.unique()]+[''] : 
    kmf_fit_model(model)
    
def create_survival_ests(in_df) : 
    track = []
    for model in in_df.model.unique() :
        kmf = KaplanMeierFitter()
        subdf = in_df[in_df['model']==model]
        n = subdf.shape[0]
        time, failure = subdf['time'].dt.days, subdf['failure']
        kmf.fit(time, failure)
        year1_surv = kmf.predict(365)
        track.append((model, n, year1_surv))
        
    df = pd.DataFrame(track, columns = ['model','n_sample','expected_KM_survival'])
    return df

surv_KM_df = create_survival_ests(survival_df)
surv_KM_df

# COMMAND ----------

kmf = KaplanMeierFitter()
subdf = survival_df.copy()
n = subdf.shape[0]
time, failure = subdf['time'].dt.days, subdf['failure']
kmf.fit(time, failure)
year1_surv = kmf.predict(365)
year1_surv

# COMMAND ----------

# MAGIC %md ## Survival Machine Learning

# COMMAND ----------

from sksurv.datasets import get_x_y
survival_df['time_use'] = survival_df['end_mech_age'] - survival_df['start_mech_age']
#survival_df['time'] = survival_df['time'].dt.days

X, y = get_x_y(survival_df, attr_labels = ['failure','time'], pos_label = 1, survival=True)
X.drop('end_mech_age', axis=1, inplace=True)
X_cols_in = [*X.columns]

# COMMAND ----------

model_dummies = pd.get_dummies(X['model'])

X_0 = pd.concat([X.drop(['model', 'mindate', 'maxdate'],axis=1), model_dummies], axis=1)
X_0
X_0_cols_in = [*X_0.columns]
from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test, model_train, model_test = train_test_split(
    X_0, 
    y,
    X['model'],
    test_size=0.2,
    random_state=555
)
X_train.shape, X_test.shape, y_train.shape, y_test.shape, model_train.shape, model_test.shape

# COMMAND ----------


from sksurv.ensemble import RandomSurvivalForest, GradientBoostingSurvivalAnalysis
from sksurv.metrics import (concordance_index_censored,
                            cumulative_dynamic_auc)

rsf = RandomSurvivalForest(n_estimators=200, #default 100
                           min_samples_split=10, #default 6
                           min_samples_leaf=15, #default 3
                           #max_features="None", #auto , sqrt, log2
                           n_jobs=-1,
                           random_state=8)
rsf.fit(X_train, y_train)

# CI (concordance index) score
print(rsf.score(X_test, y_test))
#est_cph_tree = GradientBoostingSurvivalAnalysis(
#    loss = 'coxph', n_estimators=70, learning_rate=0.9, max_depth=2, random_state=8)

#est_cph_tree.fit(X_train, y_train)
#cindex = est_cph_tree.score(X_test, y_test)
#print(round(cindex, 3))

# COMMAND ----------

import eli5
from eli5.sklearn import PermutationImportance

perm = PermutationImportance(rsf, n_iter=40, random_state=9)
perm.fit(X_test, y_test)
eli5.show_weights(perm, feature_names=X_0_cols_in)


# COMMAND ----------

fi_ci = [*zip(perm.feature_importances_ - 1.96 * perm.feature_importances_std_, perm.feature_importances_ + 1.96 * perm.feature_importances_std_)]
bounds = dict(zip([*X_train.columns], fi_ci))
plt.bar([*range(len(bounds))], perm.feature_importances_,
       tick_label=[*bounds.keys()],
       #yerr=np.array(fi_ci).T
       )
for i in range(len(bounds)) : 
    plt.plot([i,i], fi_ci[i], color='red')
plt.xticks(rotation=90)
plt.title('feature importance with 95% confidence interval')
plt.show()

# COMMAND ----------

perm.feature_importances_

# COMMAND ----------

# MAGIC %md ### Continuous feature for model based on KM estimate

# COMMAND ----------

surv_KM_df_train = create_survival_ests(survival_df.loc[model_train.index])
surv_KM_df_train

# COMMAND ----------

train_dict = surv_KM_df_train[['model','expected_KM_survival']].set_index('model').to_dict()
train_dict['expected_KM_survival']

# COMMAND ----------

X_train_new = pd.concat([X_train[['start_mech_age','mean_length','segments','time_use']], model_train], axis=1).replace({'model':train_dict['expected_KM_survival']})
X_test_new = pd.concat([X_test[['start_mech_age','mean_length','segments','time_use']], model_test], axis=1).replace({'model':train_dict['expected_KM_survival']})
rsfc = RandomSurvivalForest(n_estimators=200, #default 100
                           min_samples_split=10, #default 6
                           min_samples_leaf=15, #default 3
                           #max_features="None", #auto , sqrt, log2
                           n_jobs=-1,
                           random_state=8)
rsfc.fit(X_train_new, y_train)

# CI (concordance index) score
print(rsfc.score(X_test_new, y_test))


# COMMAND ----------

permc = PermutationImportance(rsfc, n_iter=40, random_state=9)
permc.fit(X_test_new, y_test)
eli5.show_weights(permc, feature_names=[*X_train_new.columns])

# COMMAND ----------

fi_cic = [*zip(permc.feature_importances_ - 1.96 * permc.feature_importances_std_, permc.feature_importances_ + 1.96 * permc.feature_importances_std_)]
boundsc = dict(zip([*X_train_new.columns], fi_cic))
plt.bar([*range(len(boundsc))], permc.feature_importances_,
       tick_label=[*boundsc.keys()],
       #yerr=np.array(fi_ci).T
       )
for i in range(len(boundsc)) : 
    plt.plot([i,i], fi_cic[i], color='red')
plt.xticks(rotation=90)
plt.title('feature importance with 95% confidence interval')
plt.show()

# COMMAND ----------

# MAGIC %md # Incorporate with segment pricing values

# COMMAND ----------

pricing_matrix_xgb = pd.read_csv(base_dbfs_modelpath + '/pricing_matrix_xgb_may23.csv')#.drop('Unnamed: 0', axis=1)
pricing_matrix_xgb

# COMMAND ----------

overall_pricing_output = pd.read_csv(base_dbfs_modelpath + '/overall_pricing_may23.csv')
in_cols = overall_pricing_output.columns
overall_pricing_output.columns = ['model'] + [*in_cols][1:]
overall_pricing_output

# COMMAND ----------

actual_rate_by_segment = pd.read_csv(base_dbfs_modelpath + '/actual_rate_by_model_may23.csv')#.drop('Unnamed: 0', axis=1)
actual_rate_by_segment

# COMMAND ----------

pricing_output_mean = (overall_pricing_output['overall_predicted_prob'].values * actual_rate_by_segment['count'].values).sum() / actual_rate_by_segment['count'].values.sum()

# COMMAND ----------

overall_pricing_output['relativity'] = overall_pricing_output['overall_predicted_prob'] / pricing_output_mean
overall_pricing_output

# COMMAND ----------

#exp_KM_mean = (surv_KM_df['n_sample'] * surv_KM_df['expected_KM_survival']).sum() / surv_KM_df['n_sample'].sum()
exp_KM_mean = year1_surv
surv_KM_df['KM_relativity'] = (1 - surv_KM_df['expected_KM_survival']) / (1 - exp_KM_mean)
surv_KM_df

# COMMAND ----------

def create_pair(price_out, KM_out) : 
    model = price_out[['model','relativity']]
    km = KM_out[['model','n_sample','KM_relativity']]
    combo = model.merge(km, left_on = 'model', right_on = 'model').sort_values('n_sample',ascending=False).drop('n_sample',axis=1)
    xlab = combo['model'].values
    y0, y1 = combo['relativity'], combo['KM_relativity']
    spread = 0.4
    n_x = len(xlab)
    x0_pos, x1_pos = np.arange(n_x) - spread/2, np.arange(n_x) + spread/2
    plt.figure(figsize=(25,12))
    plt.bar(x0_pos, y0, width = spread)
    plt.bar(x1_pos, y1, width = spread)
    plt.legend(['Model Relativity','KM relativity'])
    plt.hlines(1, xmin=x0_pos.min()-spread, xmax=x1_pos.max()+spread, linestyle=':', color='red')
    plt.xticks(np.arange(n_x), xlab, rotation=90)
    plt.title("XGB model relativity vs Kaplan Meier estimate relativity\nSorted in decreasing order of n-observations\nKM usually punishes less than XGB model")
    plt.show()
    #return xlab, y0, y1
create_pair(overall_pricing_output, surv_KM_df)

# COMMAND ----------

1-exp_KM_mean

# COMMAND ----------

# MAGIC %md # Develop pricing
# MAGIC 
# MAGIC first, model for base probability
# MAGIC 
# MAGIC next, conservative or aggressive
# MAGIC 
# MAGIC next, mechanical age factors (based on conservative/aggressive choice)
# MAGIC 
# MAGIC next, segment journey factors based on expected use
# MAGIC 
# MAGIC next, develop 1y, 2y, 3y rates

# COMMAND ----------

# One year survival probability

surv_KM_df

# COMMAND ----------

# mechanical age factors
from itertools import product
models = surv_KM_df['model'].values
ages = ['low','medlow','medhigh','high']
length_vars = [f'length_q{repr(i)}' for i in range(1,5)]
length_varsprob = [x + "_prob" for x in length_vars]

strategy = {'aggressive':np.min, 'conservative':np.max, 'neutral':lambda x : np.percentile(x, 50, interpolation='linear'), 'agnostic' : 1.}

track_list = []
for m, a in product(models, ages) : 
    overall = overall_pricing_output[overall_pricing_output['model']==m][length_vars + ['overall_predicted_prob']]
    priced = pricing_matrix_xgb[(pricing_matrix_xgb['model']==m) & (pricing_matrix_xgb['age']==a)]
    ratio0 = priced[length_varsprob].values / overall[length_vars].values
    for k, fnc in strategy.items() : 
        if k != 'agnostic' : 
            factor = fnc(ratio0)
        else : 
            factor = fnc
        track_list.append((m,a,k,factor))
factors = pd.DataFrame(track_list, columns=['model','relative_age','strategy','factor'])
factors

# COMMAND ----------

#rel_age_hours = {'Optima/Ultra/Ultima XTC/XL 1800/2100/2500': np.array([18633., 25981., 27513., 29000., 31016.]),
# 'Vector 8100 Standby only': np.array([    0.  ,  5695.25, 13084.  , 19233.25, 52041.  ]),
# 'Vector 8500': np.array([    0.,  1473.,  4927.,  7502., 22910.]),
# 'Vector 8500, 8600MT': np.array([    0. ,  4939.5,  6510. , 10478.5, 31234. ]),
# 'X4 7300': np.array([    0.  ,  5294.25,  6970.  ,  8930.75, 23789.  ]),
# 'X4 7300 ADE': np.array([   0. ,  201.5,  750. , 1828.5, 6236. ]),
# 'X4 7500': np.array([ 6140. , 11138.5, 12576. , 13875. , 20069. ]),
# 'other': np.array([23503., 25124., 36019., 40636., 49148.])}
import pickle
model_dir = "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_models"
with open(model_dir + '/age_dict_may23.pickle', 'rb') as handle:
    rel_age_hours = pickle.load(handle)
hour_ranges = {m : dict(zip(ages,[rel_age_hours[m][i: i+2] for i in range(4)])) for m in models}

# COMMAND ----------

import time
time.localtime().tm_year,time.localtime().tm_mon, time.localtime().tm_mday
lt = time.localtime()
sufx = '-'.join((repr(lt.tm_year), repr(lt.tm_mon).zfill(2), repr(lt.tm_mday).zfill(2)))

# COMMAND ----------

exp_surv_dict = surv_KM_df[['model','expected_KM_survival']].set_index('model').to_dict()['expected_KM_survival']
factor_rate = factors.copy()
factor_rate['surv_1year_prob'] = factor_rate['model'].replace(exp_surv_dict)
factor_rate['failure_1year_prob'] = 1- factor_rate['surv_1year_prob']
hour_lookup = lambda x, idx : hour_ranges[x['model']][x['relative_age']][idx]
day_lookup = lambda x, idx : hour_lookup(x, idx) / 24.

factor_rate['min_days'] = factor_rate.apply(lambda x : day_lookup(x,0), axis=1)
factor_rate['max_days'] = factor_rate.apply(lambda x : day_lookup(x,1), axis=1)

factor_rate.to_csv(base_dbfs_modelpath + f"/factor_rate_KM_surv_{sufx}.csv", index=False)
factor_rate

# COMMAND ----------

def get_file_url_carrier(file) : 
    s0 = "https://dbc-52ae8aa6-0ea9.cloud.databricks.com/" 
    s1 = "files/shared_uploads/pnormile@parsyl.com/carrier_models/" + file
    s2 = "?o=817889694835938"
    return s0 + s1 + s2
get_file_url_carrier(f'factor_rate_KM_surv_{sufx}.csv')

# COMMAND ----------

# MAGIC %md #Dynamic Pricing Matrix

# COMMAND ----------

def pricing_matrix_dynamic(survival_matrix : pd.DataFrame,
                           ur_factor : float,
                           lambda_1 ,#: float,
                           lambda_2 ,#: float,
                           loss_ratio : float,
                           discount_rate : float,
                           lapse_rate : float,
                           coverage_limit : int,
                           actual_expected_claim : float
                          ) -> pd.DataFrame :
    """
    
    Create pricing matrix based on given set of inputs
    take survival matrix (has survival prob for model and rating factor for age/strategy)
    and add calculations for premium development
    can be improved to allow for dynamic policy age (fixed to 3 years now) and 
    alternative assumptions (like claim => no future policy) (currently claimants are 
    able to renew policy at next policy year)
    
    survival matix -> contains columns model, relative_age, strategy, factor, surv_1year_prob, 
        failure_1year_prob (can contain more)
    ur_factor -> global factor that reduces failure events to claim events. we assume not all 
        mechanical/heat failures lead to claims 
            in (0,1]
    lambda_1 -> constant hazard rate to extrapolate survival probability for year 1-2
            in [0,inf)
    lambda_2 -> constant hazard rate to extrapolate survival probability for year 2-3
            in [0,inf)
    loss_ratio -> target ratio of claims to premium
            in [0,1]
    discount_rate -> discount rate for calculating expected present value of benefits & premiums
            in [0, 1)
    lapse_rate -> percentage of policy holders expected to lapse in a given year
            in [0,1)
            
    coverage_limit -> coverage for policy
            in {250000, 500000}
    
    actual_expected_calim -> expected value for claim amounts
            must be less than or equal to coverage_limit
    
    """
    
    #discount_rate = float(discount_rate)
    #lapse_rate = float(lapse_rate)
    nec_model_cols = ['model', 'relative_age', 'strategy', 'factor', 'surv_1year_prob', 'failure_1year_prob']
    in_cols = [*survival_matrix.columns]
    for col in nec_model_cols : 
        assert col in in_cols, f'{col} not found in survival_matrix columns'
    assert 0 < ur_factor <= 1 , 'ur_factor must be greater than 0 and at most 1'
    if type(lambda_1) == float and type(lambda_2) == float : 
        assert lambda_1 >= 0 and lambda_2 >= 0, 'lambdas must be at least zero'
    else : 
        assert (lambda_1 >= 0).all() and (lambda_2 >= 0).all(), 'lambdas must be at least zero'
    assert 0 <= loss_ratio <= 1, 'loss_ratio must be between zero and one'
    assert (0 <= discount_rate < 1) and (0 <= lapse_rate < 1), 'lapse/discount must be positive numbers less than 1'
    assert coverage_limit in [250000, 500000], 'coverages of 250000 or 500000 considered at this time'
    assert 0 < actual_expected_claim <= coverage_limit, 'expected claims must be positive & at most the coverage limit'
    
    # discounts & lapse
    
    powers = np.arange(4)
    disc_factor = (1. + discount_rate) ** -1
    discount_rates = np.power(disc_factor, powers)
    
    lapse_factor = (1. - lapse_rate)
    lapse_rates = np.power(lapse_factor, powers - 1)[1:]
    
    
    matrix = survival_matrix.copy()
    keycol = matrix[['model','relative_age','strategy']].apply(lambda x : '|'.join(x), axis=1)
    matrix.insert(0, 'key', keycol)
    
    #recalc survival & failure based on ur_factor
    matrix['Recalc 1y survival'] = 1 - ur_factor * (1 - matrix['surv_1year_prob'])
    matrix['Recalc 1y failure'] = ur_factor * matrix['failure_1year_prob']
    matrix['lambda_1'] = lambda_1
    matrix['lambda_2'] = lambda_2
    
    # extrapolate 2,3 year survival & failure
    surv_2, surv_3 = np.exp(-matrix['lambda_1']), np.exp(-matrix['lambda_2'])
    matrix['Calc 2y survival'] = matrix['Recalc 1y survival'] * surv_2
    matrix['Calc 2y failure'] = 1 - matrix['Calc 2y survival']
    matrix['Calc 3y survival'] = matrix['Calc 2y survival'] * surv_3
    matrix['Calc 3y failure'] = 1- matrix['Calc 3y survival']
    
    #probability failure in a year
    matrix['Pr(Pay 1y)'] = matrix['Recalc 1y failure']
    matrix['Pr(Pay 2y)'] = matrix['Calc 2y failure'] - matrix['Recalc 1y failure']
    matrix['Pr(Pay 3y)'] = matrix['Calc 3y failure'] - matrix['Calc 2y failure']
    
    # Expected Present Value of benfits
    matrix['EPV[Claims 1y]'] = matrix['Pr(Pay 1y)'] * actual_expected_claim * discount_rates[1] * lapse_rates[0]
    matrix['EPV[Claims 2y]'] = matrix['Pr(Pay 2y)'] * actual_expected_claim * discount_rates[2] * lapse_rates[1]
    matrix['EPV[Claims 3y]'] = matrix['Pr(Pay 3y)'] * actual_expected_claim * discount_rates[3] * lapse_rates[2]
    # adjusted claims
    matrix['AdjEPV[Claims 1y]'] = matrix['EPV[Claims 1y]'] * matrix['factor']
    matrix['AdjEPV[Claims 2y]'] = matrix['EPV[Claims 2y]'] * matrix['factor']
    matrix['AdjEPV[Claims 3y]'] = matrix['EPV[Claims 3y]'] * matrix['factor']
    # total expected benefits paid
    matrix['EPV Ben Paid'] = matrix['AdjEPV[Claims 1y]'] + matrix['AdjEPV[Claims 2y]'] + matrix['AdjEPV[Claims 3y]']
    matrix['EPV Ben + Exp + Profit'] = matrix['EPV Ben Paid'] / loss_ratio
    
    # Premium annuity for determining annual premium, assumes only exit is lapse
    matrix['Premium Annuity'] = (discount_rates[:-1] * lapse_rates).sum()
    # annual premium
    matrix['Annual Premium'] = matrix['EPV Ben + Exp + Profit'] / matrix['Premium Annuity']   
    matrix['monthly'] = matrix['Annual Premium'] / 12
    
    
    return matrix

matrix = pricing_matrix_dynamic(factor_rate,0.05,0.034,0.04,0.7,0,0,250000, 250000)
#matrix

# COMMAND ----------

matrix[(matrix['model']=='Vector 8500') & (matrix['strategy']=='neutral')]

# COMMAND ----------

matrix.to_csv(base_dbfs_modelpath + f"/carrier_pricing_matrix_{sufx}.csv", index=False)
get_file_url_carrier(f"carrier_pricing_matrix_{sufx}.csv")

# COMMAND ----------

np.exp(np.log(0.9)*1.05)

# COMMAND ----------

def pricing_matrix_dynamic_autolambda(survival_matrix : pd.DataFrame,
                                      ur_factor : float,
                                      lambda_1_factor : float,
                                      lambda_2_factor : float,
                                      loss_ratio : float,
                                      discount_rate : float,
                                      lapse_rate : float,
                                      coverage_limit : int,
                                      actual_expected_claim : float
                                     ) -> pd.DataFrame :
    """
    
    Use pricing_matrix_dynamic function but create reasonable lambda based on inputs
    
    survival matix -> contains columns model, relative_age, strategy, factor, surv_1year_prob, 
        failure_1year_prob (can contain more)
    ur_factor -> global factor that reduces failure events to claim events. we assume not all 
        mechanical/heat failures lead to claims 
            in (0,1]
    lambda_1_factor -> constant hazard rate to extrapolate survival probability for year 1-2
            in [1.0,inf)
    lambda_2_factor -> constant hazard rate to extrapolate survival probability for year 2-3
            in [1.0,inf)
    loss_ratio -> target ratio of claims to premium
            in [0,1]
    discount_rate -> discount rate for calculating expected present value of benefits & premiums
            in [0, 1)
    lapse_rate -> percentage of policy holders expected to lapse in a given year
            in [0,1)
            
    coverage_limit -> coverage for policy
            in {250000, 500000}
    
    actual_expected_calim -> expected value for claim amounts
            must be less than or equal to coverage_limit
    
    """
        
    #discount_rate = float(discount_rate)
    #lapse_rate = float(lapse_rate)
    nec_model_cols = ['model', 'relative_age', 'strategy', 'factor', 'surv_1year_prob', 'failure_1year_prob']
    in_cols = [*survival_matrix.columns]
    for col in nec_model_cols : 
        assert col in in_cols, f'{col} not found in survival_matrix columns'
    assert 0 < ur_factor <= 1 , 'ur_factor must be greater than 0 and at most 1'
    assert lambda_1_factor >= 1. and lambda_2_factor >= 1., 'lambdas must be at least zero'
    assert 0 <= loss_ratio <= 1, 'loss_ratio must be between zero and one'
    assert (0 <= discount_rate < 1) and (0 <= lapse_rate < 1), 'lapse/discount must be positive numbers less than 1'
    assert coverage_limit in [250000, 500000], 'coverages of 250000 or 500000 considered at this time'
    assert 0 < actual_expected_claim <= coverage_limit, 'expected claims must be positive & at most the coverage limit'
    
    # discounts & lapse
    
    lambda_0 = -np.log(1 - ur_factor * (1 - survival_matrix['surv_1year_prob']))
    lambda_1, lambda_2 = lambda_1_factor * lambda_0, lambda_2_factor * lambda_0
    
    matrix = pricing_matrix_dynamic(survival_matrix,
                                    ur_factor,
                                    lambda_1,
                                    lambda_2,
                                    loss_ratio,
                                    discount_rate,
                                    lapse_rate,
                                    coverage_limit,
                                    actual_expected_claim
                                   )
    return matrix
pricing_matrix_dynamic_autolambda(factor_rate,0.3,1.05,1.1,0.7,0,0,250000, 250000)

# COMMAND ----------

# MAGIC %md 
# MAGIC # Update initial survival probabilities

# COMMAND ----------

(0.025 * 0.2)

# COMMAND ----------

factor_rate_alt = factor_rate.copy()
# reduce factor slightly , average around 0.03 * 0.35 = 0.0075
factor_rate_alt['failure_1year_prob'] = np.power(factor_rate['failure_1year_prob']/ (1-year1_surv), 0.75) * (0.025 * 0.20 * 0.25)
factor_rate_alt['surv_1year_prob'] = 1 - factor_rate_alt['failure_1year_prob']

# COMMAND ----------

matrix_alt = pricing_matrix_dynamic(factor_rate_alt,1,0.009*0.25,0.0095*0.25,0.7,0,0,250000, 200000)
matrix_alt

# COMMAND ----------

savename = f"/carrier_pricing_matrix_heuristic_example_{sufx}.csv"
matrix_alt.to_csv(base_dbfs_modelpath + savename, index=False)
get_file_url_carrier(savename[1:])

# COMMAND ----------

# MAGIC %md 
# MAGIC 2.5% failure

# COMMAND ----------

def create_based_on_failure(fail) : 
    cols = ['model', 'relative_age', 'strategy', 'factor', 'surv_1year_prob', 'failure_1year_prob']
    ex_data = [
        ('2.5 percent','x','x',1.,1-fail, fail),
    ]
    example_df_0= pd.DataFrame(ex_data, columns=cols)
    return pricing_matrix_dynamic(example_df_0, 1,fail*1.05,fail * 1.1,0.7,0,0,250000, 250000)
create_based_on_failure(0.025)

# COMMAND ----------

# MAGIC %md
# MAGIC 2.5% failure, 20 percent are mechanical w/claim

# COMMAND ----------

create_based_on_failure(0.025 * 0.2)

# COMMAND ----------

# MAGIC %md 
# MAGIC Quarter of those because most alarms are for nonsense

# COMMAND ----------

create_based_on_failure(0.025 * 0.2 * 0.25)

# COMMAND ----------

create_based_on_failure(0.017)

# COMMAND ----------

# MAGIC %md # Fixed probability for all models

# COMMAND ----------

factor_rate_new = factor_rate.copy()
factor_rate_new['surv_1year_prob'] = exp_KM_mean
factor_rate_new['failure_1year_prob'] = 1 - factor_rate_new['surv_1year_prob']
new_matrix = pricing_matrix_dynamic_autolambda(factor_rate_new,0.1,1.05,1.1,0.7,0,0,250000, 200000)
filter0 = (new_matrix['model'] != 'other') & (new_matrix['model'] != 'Optima/Ultra/Ultima XTC/XL 1800/2100/2500')
filter1 = (new_matrix['strategy'] == 'neutral')
new_matrix[filter0 & filter1]

# COMMAND ----------



# COMMAND ----------

savename = f"/carrier_pricing_matrix_constant_prob_example_{sufx}.csv"
new_matrix.to_csv(base_dbfs_modelpath + savename, index=False)
get_file_url_carrier(savename[1:])
