# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

import mlflow
import shap
active_dir = public_dir('arm/assets/active_learning')
svm_logged_model = 'runs:/87bc44166a1d4bdf95c56695c13ce006/model'#,'runs:/87c568caeeee4ab2ba3223bb84b5bdb1/model'
with open(os.path.join(active_dir,'svm_model.pkl'), 'rb') as file : 
    svm_pkl = pickle.load(file)
svm_loaded_model = mlflow.pyfunc.load_model(svm_logged_model)

lr_logged_model = 'runs:/447a45dbc6f64b6d897bb3ab42e4e556/model'#,'runs:/2d2276227a404e9098496ff6c98beab6/model'
with open(os.path.join(active_dir,'lr_model.pkl'), 'rb') as file : 
    lr_pkl = pickle.load(file)
lr_loaded_model = mlflow.pyfunc.load_model(lr_logged_model)

dt_logged_model = 'runs:/00f9d3242d304ccb9a9e94c2c76ec9f9/model'#,'runs:/237d86b66fcf4a97bb98cfd1d96850a5/model'
with open(os.path.join(active_dir,'dt_model.pkl'), 'rb') as file : 
    dt_pkl = pickle.load(file)
dt_loaded_model = mlflow.pyfunc.load_model(dt_logged_model)



def get_matches_df(matches, notmatches, random_nomatches=None) : 
    """
    get a feature-distance dataframe with labels
    random no-matches is a random dataset of obvious mismatches
    matches are closest possible
    notmatches are close but not quite
    """
    #assert len(matches)==len(notmatches)
    #if random_nomatches is not None : 
    #    assert len(matches)==len(random_nomatches)
        
    for i,j in zip(matches, notmatches) : 
        assert len(i)==2 and len(j)==2
    
    log_and = lambda u,v : (u) & (v)
    log_or = lambda u,v : (u) | (v)
    log_not_and = lambda u,v : (~u) & (~v)
    
    filter_list = lambda x : [(comparison_table['ship_idx']==s)&(comparison_table['claim_idx']==c)
                              for s,c in x]
    filters_match = filter_list(matches)
    filters_nomatch = filter_list(notmatches)
    
    match_df = comparison_table[reduce(log_or, filters_match)].copy()
    match_df['target'] = 1
    nomatch_df = comparison_table[reduce(log_or, filters_nomatch)].copy()
    nomatch_df['target'] = 0
    
    dfs = [nomatch_df,match_df]
    
    if random_nomatches is not None : 
        filters_random = filter_list(random_nomatches)
        random_df = comparison_table[reduce(log_or, filters_random)].copy()
        random_df['target'] = 0
        dfs.append(random_df)
    else : 
        filters_random = []
    out_df = pd.concat(dfs, axis=0).set_index(['ship_idx','claim_idx'])
    not_matches = (comparison_table[~(reduce(log_or, filters_match) | 
                                     reduce(log_or, filters_nomatch) | 
                                     reduce(log_or, filters_random))]
                  ).set_index(['ship_idx','claim_idx'])
    
    return out_df, not_matches

with open(os.path.join(active_dir,'hand_picked_matches.pkl'), 'rb') as file : 
    matches = pickle.load(file)
with open(os.path.join(active_dir,'hand_picked_notmatches.pkl'), 'rb') as file : 
    notmatches = pickle.load(file)
with open(os.path.join(active_dir, 'hand_icked_random.pkl'), 'rb') as file : 
    random_nomatches = pickle.load(file)



save_path = os.path.join(asset_path, 'fuzzy', 'claim_shipment_all_compare.parquet')
lookup = pd.read_parquet(os.path.join(asset_path,'arm_claim_membership_lookup'))
comparison_table = pd.read_parquet(save_path).merge(lookup, how='left', left_on='claim_idx', right_on='index')
data = comparison_table[comparison_table['client_member']!='Tercero'].drop(['index','cluster','client_member'],axis=1).set_index(['claim_idx','ship_idx'])
#manually fix nectarine claim
data.loc[(2449,4003),'prod_distance']=0.
x,pool = get_matches_df(matches, notmatches, random_nomatches)
x = x[x['client_member']!='Tercero'].reset_index().drop(['index','cluster','client_member'],axis=1).set_index(['claim_idx','ship_idx'])
x,y = x.drop('target', axis=1), x['target']
data100 = shap.utils.sample(X=data, nsamples=350)
x2 = pd.concat([x,data100],axis=0)

# COMMAND ----------

#fig,axs = plt.subplots(nrows=1,ncols=3,figsize=(30,8))
for i, v in enumerate([svm_loaded_model,lr_loaded_model,dt_loaded_model]) :
 #   ax = axs[i]
    shap.partial_dependence_plot(
        "vessel_distance", v.predict, x2, ice=False,
        model_expected_value=True, feature_expected_value=True#,ax=ax
    )

plt.show()

# COMMAND ----------

for i, v in enumerate([svm_loaded_model,lr_loaded_model,dt_loaded_model]) :
 #   ax = axs[i]
    shap.partial_dependence_plot(
        "time_distance", v.predict, x2, ice=False,
        model_expected_value=True, feature_expected_value=True#,ax=ax
    )

plt.show()

# COMMAND ----------

for i, v in enumerate([svm_loaded_model,lr_loaded_model,dt_loaded_model]) :
 #   ax = axs[i]
    shap.partial_dependence_plot(
        "pol_distance", v.predict, x2, ice=False,
        model_expected_value=True, feature_expected_value=True#,ax=ax
    )

plt.show()

# COMMAND ----------

for i, v in enumerate([svm_loaded_model,lr_loaded_model,dt_loaded_model]) :
 #   ax = axs[i]
    shap.partial_dependence_plot(
        "pod_distance", v.predict, x2, ice=False,
        model_expected_value=True, feature_expected_value=True#,ax=ax
    )

plt.show()

# COMMAND ----------

for i, v in enumerate([svm_loaded_model,lr_loaded_model,dt_loaded_model]) :
 #   ax = axs[i]
    shap.partial_dependence_plot(
        "prod_distance", v.predict, x2, ice=False,
        model_expected_value=True, feature_expected_value=True#,ax=ax
    )

plt.show()

# COMMAND ----------

y.iat[109]

# COMMAND ----------

svm_explainer = shap.Explainer(svm_loaded_model.predict, x2)
svm_shap_values = svm_explainer(x2)
lr_explainer = shap.Explainer(lr_loaded_model.predict, x2)
lr_shap_values = lr_explainer(x2)
dt_explainer = shap.Explainer(dt_loaded_model.predict, x2)
dt_shap_values = dt_explainer(x2)

# COMMAND ----------

sample_ind=109
shap.plots.waterfall(svm_shap_values[sample_ind], max_display=14)
shap.plots.waterfall(lr_shap_values[sample_ind], max_display=14)
shap.plots.waterfall(dt_shap_values[sample_ind], max_display=14)

# COMMAND ----------

sample_ind=112
shap.plots.waterfall(svm_shap_values[sample_ind], max_display=14)
shap.plots.waterfall(lr_shap_values[sample_ind], max_display=14)
shap.plots.waterfall(dt_shap_values[sample_ind], max_display=14)

# COMMAND ----------

shap.plots.beeswarm(svm_shap_values)
shap.plots.beeswarm(lr_shap_values)
shap.plots.beeswarm(dt_shap_values)

# COMMAND ----------

list(zip(data.columns,dt_pkl.feature_importances_)), list(zip(data.columns,lr_pkl.coef_[0]))  

# COMMAND ----------

fig,axs = plt.subplots(nrows=1,ncols=2, figsize=(30,8))
ax=axs[0]
ax.bar([*range(len(dt_pkl.feature_importances_))],dt_pkl.feature_importances_)
ax.set_xticklabels([*data.columns],rotation=90)
ax=axs[1]
ax.bar([*range(len(lr_pkl.coef_[0]))],lr_pkl.coef_[0])
ax.set_xticklabels([*data.columns],rotation=90)
plt.show()

# COMMAND ----------

plt.bar([*range(len(dt_pkl.feature_importances_))],dt_pkl.feature_importances_)
plt.xticks([*range(len(dt_pkl.feature_importances_))],data.columns, rotation=90)
plt.show()
plt.bar([*range(len(lr_pkl.coef_[0]))],lr_pkl.coef_[0])
plt.xticks([*range(len(lr_pkl.coef_[0]))],data.columns, rotation=90)
plt.show()
