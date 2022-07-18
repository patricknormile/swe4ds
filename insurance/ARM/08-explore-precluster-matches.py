# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

# MAGIC %md 
# MAGIC 
# MAGIC # Pre work needed before continuing
# MAGIC 
# MAGIC Not all claims are relevant, shipments are only for UCC customers. Need to isolate claims that are not for UCC purposes.
# MAGIC 
# MAGIC Not all claims result in payment. Some are rejected, in process, in court, paid, accepted & subrogated.
# MAGIC 
# MAGIC Maybe use a slightly lower epsilon
# MAGIC 
# MAGIC More features for text vectorized fields & stop words (port)
# MAGIC 
# MAGIC Time as positive/negative distance rather than absolute

# COMMAND ----------

cluster_results = pd.read_parquet(os.path.join(asset_path, 'fuzzy','shipments_with_claims_optics_clusters.parquet'))
clms_in = pd.read_pickle(os.path.join(asset_path,'arm_clms_mod_clean.pkl'))
shipments_in = pd.read_pickle(os.path.join(asset_path,'arm_shipments_mod_clean.pkl'))
clms_in['type'] = 'claim'
shipments_in['type'] = 'ship'

# COMMAND ----------

from sklearn.feature_extraction.text import HashingVectorizer, CountVectorizer, TfidfVectorizer

# shipper
ship_vectorizer = CountVectorizer(max_features=50)
ship_vec = ship_vectorizer.fit_transform(cluster_results['shipper'])
# vessel
vess_vectorizer = CountVectorizer(max_features=100)
vess_vec = vess_vectorizer.fit_transform(cluster_results['vessel'])
# product
prod_vectorizer = CountVectorizer(max_features = 45)
prod_vec = prod_vectorizer.fit_transform(cluster_results['product'])
# pol
pol_vec = pd.get_dummies(cluster_results['pol']).to_numpy()
# pod
pod_vectorizer = CountVectorizer(max_features=200)
pod_vec = pod_vectorizer.fit_transform(cluster_results['pod'])
# time
mn,mx = cluster_results['eta'].dt.to_pydatetime().min(), cluster_results['eta'].dt.to_pydatetime().max()
t_vals = (cluster_results['eta']-mn) / np.timedelta64(1,'D') 
mn, mx = t_vals.min(), t_vals.max()
t_dist = (t_vals / (mx-mn)).to_numpy().reshape(-1,1)

# COMMAND ----------

# MAGIC %md # How many cluster-shipment combos are possible?
# MAGIC 
# MAGIC Use pre-clustering to train similar pairs but distinguish between non-exact matches

# COMMAND ----------

eps = 0.1782
eps_field = f"label_eps_{eps}"
pv = cluster_results[['source',eps_field,'index']].pivot_table(columns='source',
                                                                  index=eps_field,
                                                                   values='index',
                                                                  aggfunc=len,
                                                                  fill_value=0)
pv['combos'] = pv['claim'] * pv['ship']
pv['combos'].sum()
# tons of comparisons still to be found (15M out of 24M), but....

# COMMAND ----------

pv.iloc[1:,-1].sum()
# 99% of them are not from the outlier cluster at 0.1782, but at 0.1666 they are

# COMMAND ----------

pv.iloc[1:,-1].mean()

# COMMAND ----------

pv.iloc[:1,:][pv['claim']>0]['ship'].mean()

# COMMAND ----------

pv

# COMMAND ----------

fltr = (cluster_results['source']=='claim')&(cluster_results[eps_field]==-1)
fltr_not = (cluster_results['source']=='claim')&(cluster_results[eps_field]!=-1)
clstr_fields = ['index','shipper','vessel','product','pol','pod','eta','lat','long','source',eps_field]
outlier_claims = cluster_results[fltr][clstr_fields]
inlier_claims = cluster_results[fltr_not][clstr_fields]
outlier_claims_full = outlier_claims.merge(clms_in, left_on='index', right_index=True)
inlier_claims_full = inlier_claims.merge(clms_in, left_on='index',right_index=True)
#inlier_claims_full
#outlier_claims_full

# COMMAND ----------

# date distribution comparing outlier cluster to the rest - pretty much the same
fig,axs = plt.subplots(nrows=1, ncols=2, figsize=(22,7))
outlier_claims_full['eta'].hist(ax=axs[0])
inlier_claims_full['eta'].hist(ax=axs[1])

# COMMAND ----------

from scipy.stats import chisquare
ol_states = outlier_claims_full['ESTADO'].value_counts().sort_index()
il_states = inlier_claims_full['ESTADO'].value_counts().sort_index()
assert (ol_states.index == il_states.index).all()
chisquare(ol_states.values, (il_states.values)*(ol_states.values.sum()/il_states.values.sum()))

# COMMAND ----------

names = [*ol_states.index]
axis = np.arange(len(names))
w = 0.3
plt.bar(axis - w/2, il_states.values/il_states.values.sum(), width=w)
plt.bar(axis + w/2, ol_states.values/ol_states.values.sum(), width=w)
plt.xticks(axis,names)
plt.legend(['inlier','outlier'])
plt.title('comparing outlier cluster to inlier cluster')
plt.show()

# COMMAND ----------

inlier_claims_full.shape, outlier_claims_full.shape

# COMMAND ----------

# MAGIC %md # Plan is to focus on training on values within clusters & using active learning to improve predictions

# COMMAND ----------

def pop_eps(eps) : 
    """
    add in epsilon
    """
    eps_field = f"label_eps_{eps}"
    pv = cluster_results[['source',eps_field,'index']].pivot_table(columns='source',
                                                                      index=eps_field,
                                                                       values='index',
                                                                      aggfunc=len,
                                                                      fill_value=0)
    pv['combos'] = pv['claim'] * pv['ship']
    total = pv['combos'].sum()
    total_non_out = pv.iloc[1:,-1].sum()
    average_combos = pv['combos'].mean()
    average_no_combos = pv.iloc[1:,-1].mean()
    average_comp = pv[pv['claim']>0]['ship'].mean()
    average_no_comp = pv.iloc[:1,:][pv['claim']>0]['ship'].mean()
    return total, total_non_out, average_combos, average_no_combos, average_comp, average_no_comp
def all_eps() : 
    """
    loop through all & build dataframe
    """
    eps = [round(x,4) for x in np.linspace(0.01, 0.3, num=51)]
    el,tc,tcno,ac,acno,acc,accno = [],[],[],[],[],[],[]
    
    for e in eps : 
        #fantastic variable names :(
        tot, tot_no, av_c, av_c_no, av_cc, av_cc_no = pop_eps(e) 
        el.append(e)
        tc.append(tot)
        tcno.append(tot_no)
        ac.append(av_c)
        acno.append(av_c_no)
        acc.append(av_cc)
        accno.append(av_cc_no)
        
    epsilon_compare = {'epsilon':el,'total_combos':tc,'total_combos_non_outlier':tcno,
                       'average_combos':ac,'average_combos_non_outlier':acno,
                      'average_claim_comparisons':acc,'average_claim_comparisons_non_outlier':accno}
    outdf = pd.DataFrame(epsilon_compare)
    return outdf
    
eps_df = all_eps()
eps_df

# COMMAND ----------

fig, axs = plt.subplots(nrows=3,ncols=2, figsize=(12,14))
sns.lineplot(x='epsilon',y='total_combos',data=eps_df,ax=axs[0,0])
sns.lineplot(x='epsilon',y='total_combos_non_outlier',data=eps_df,ax=axs[0,1])
sns.lineplot(x='epsilon',y='average_combos',data=eps_df,ax=axs[1,0])
sns.lineplot(x='epsilon',y='average_combos_non_outlier',data=eps_df,ax=axs[1,1])
sns.lineplot(x='epsilon',y='average_claim_comparisons',data=eps_df,ax=axs[2,0])
sns.lineplot(x='epsilon',y='average_claim_comparisons_non_outlier',data=eps_df,ax=axs[2,1])


# COMMAND ----------

# MAGIC %md # Next Steps : 
# MAGIC 
# MAGIC  - create distance metric for each claim/shipment pair in each cluster
# MAGIC  - hand label a few from each cluster that are coreferent
# MAGIC  - build & train a small model on small data-set
# MAGIC    - hyperparameter tune with hyperopt
# MAGIC  - use active learning (modAL) to clear up grey areas and improve
# MAGIC  
# MAGIC  

# COMMAND ----------

eps = 0.1782
eps_field = f"label_eps_{eps}"
df_use = cluster_results[['index','source','shipper','vessel','product','pol','pod','eta','lat','long',eps_field]]
df_use.rename({'source':'type',eps_field:'cluster_label'},axis=1,inplace=True)

# COMMAND ----------

df_use.cluster_label.value_counts()

# COMMAND ----------

df_use[df_use.cluster_label==23]

# COMMAND ----------

# MAGIC %md ## Distances

# COMMAND ----------

from sklearn.metrics.pairwise import cosine_similarity, cosine_distances, manhattan_distances, euclidean_distances

def find_sim_cluster(cluster_label) : 
    """
    calculate pairwise similarity for all elements in cluster
    """
    filter_array = (df_use['cluster_label']==cluster_label)
    ship_vec_f = ship_vec[filter_array]
    vess_vec_f = vess_vec[filter_array]
    prod_vec_f = prod_vec[filter_array]
    pol_vec_f = pol_vec[filter_array]
    pod_vec_f = pod_vec[filter_array]
    t_dist_f = t_dist[filter_array]
    id_type = df_use[filter_array][['index','type']]
    
    # shipper
    cs_ship = cosine_distances(ship_vec_f, ship_vec_f)#, dense_output=False)
    # vessel
    cs_vess = cosine_distances(vess_vec_f, vess_vec_f)#, dense_output=False)
    # product
    cs_prod = cosine_distances(prod_vec_f, prod_vec_f)#, dense_output=False)
    # pol
    cs_pol = cosine_distances(pol_vec_f, pol_vec_f)#, dense_output=False)
    # pod
    cs_pod = cosine_distances(pod_vec_f, pod_vec_f)#, dense_output=False)
    # time
    sim_time = manhattan_distances(t_dist_f, t_dist_f, )
    #assert sim_time.min()>=0. and sim_time.max()<=1.
    #sim_time = 1 - sim_time
    
    
    return cs_ship,cs_vess,cs_prod,cs_pol,cs_pod,sim_time


# COMMAND ----------

from itertools import permutations, combinations, product

def get_distance(shp_id, clm_id, distance_array) : 
    """
    get distance from matrix
    """
    
    return distance_array[shp_id, clm_id]
    

def distance_all(clstr, distance_arrays,names) : 
    """
    get all distances for valid pairs
    could make this faster by extracting matrix row/column instead of looping?
    """
    x = df_use[df_use['cluster_label']==clstr].copy()
    x = x.reset_index()
    out = []
    #out = pd.DataFrame()
    shps, clms = x[x['type']=='ship'], x[x['type']=='claim']
    id_lookup = dict(zip([tuple(y) for y in x[['index','type']].values],x.index))
    if len(shps) > 0 and len(clms) > 0 : 
        for i,j in product(shps['index'].values, clms['index'].values) : 
            dists = []
            #shp_id, clm_id = shps[(shps['index']==i)].index, clms[(clms['index']==j)].index
            shp_id, clm_id = id_lookup[(i,'ship')], id_lookup[(j,'claim')]
            for ar in distance_arrays : 
                dists.append(get_distance(int(shp_id),int(clm_id),ar))
            #print(f"\tcompleted for {i},{j}")
            out.append([i,j, clstr]+dists)
            #print(out.shape)
            #out = pd.concat([out, pd.DataFrame(pd.Series([i,j,clstr]+dists).T, columns=['ship_idx','claim_idx','cluster']+names)],axis=1)
    return pd.DataFrame(out, columns=['ship_idx','claim_idx','cluster']+names)


#distance_all(23,[fff[1]],['vessel_distance'])

# COMMAND ----------

def create_distances_clstr(clstr) : 
    """
    combine the steps to get distances by cluster
    """
    cs_ship,cs_vess,cs_prod,cs_pol,cs_pod,sim_time = find_sim_cluster(clstr)
    names = ['shipper_distance','vessel_distance','prod_distance','pol_distance','pod_distance','time_distance']
    out_df = distance_all(clstr, [cs_ship,cs_vess,cs_prod,cs_pol,cs_pod,sim_time], names)
    return out_df
#create_distances_clstr(42)#23

# COMMAND ----------

# MAGIC %md ### Store distances

# COMMAND ----------

save_path = os.path.join(asset_path, 'fuzzy', 'claim_shipment_cluster_compare.parquet')
clstrs = df_use['cluster_label'].unique()
do_again = False #use this if on single-node-large
if do_again :
    dfs = []
    for c in clstrs : 
        print(f"starting {c}")
        df = create_distances_clstr(c)
        if df.shape[0] > 0 : 
            dfs.append(df)
        del df
        print(f"{c} complete!")    
    outdf = pd.concat(dfs, axis=0)
    del dfs
    outdf.to_parquet(save_path)

comparison_table = pd.read_parquet(save_path)

# COMMAND ----------

# MAGIC %md # Examine pairs 
# MAGIC 
# MAGIC This section is mostly manual checking to find good potential matches, as well as less-good potential matches so a learner can learn how to assign claim probability to a shipment. 
# MAGIC 
# MAGIC The cells are used as needed by swapping hard-coded values for claims and trying to find the best possible claim/shipment pair, as well as a less ideal claim/shipment pair. 

# COMMAND ----------

def closest_sum(claim) : 
    df = comparison_table.copy()
    df = df[df['claim_idx']==claim]
    df['total_cost'] = df['shipper_distance']+df['vessel_distance']+df['prod_distance']+df['pol_distance']+df['pod_distance']+df['time_distance']
    return df.sort_values('total_cost')

# COMMAND ----------

# get sample of possible matches for cluster, add addtl filters if needed
c=0
comparison_table[(comparison_table['cluster']==c)].sample(30)# & (comparison_table['claim_idx']==839) & (comparison_table['prod_distance']<1) & (comparison_table['pol_distance']<1) & (comparison_table['pod_distance']<1)]

# COMMAND ----------

# find closest pair to a shipment
# generally avoid ones where all match except time dist > 0.1 because that is probably a time-edge case
closest_sum(263).head(20)

# COMMAND ----------

# check a few for this cluster
df_use[(df_use['cluster_label']==c) & (df_use['index'].isin([2092,263]))]

# COMMAND ----------

# get link to look at claim
clms_in.iloc[1216]['full_link']

# COMMAND ----------

# random pair
def random_df(claim,ship=None) : 
    df0 = df_use[(df_use['type']=='claim')&(df_use['index']==claim)]
    if ship is None : 
        df1 = df_use[(df_use['type']=='ship')].sample()
    else : 
        df1 = df_use[(df_use['type']=='ship')&(df_use['index']==ship)]
    return pd.concat([df0,df1],axis=0)
#random_df(3554,12223)
random_df(3329)

# COMMAND ----------

# MAGIC %md ### Hand label a bunch of examples
# MAGIC 
# MAGIC what if you pick closest one? 
# MAGIC 
# MAGIC elbow method for each cluster - start out with universe of possibilities, end is down to one point, but where is optimal stopping point?

# COMMAND ----------

##### Pairs
### shipment, then claim

matches = [
    [15619,707],[12246,3492],[11833,3491],[10751,3545],[1611,3015],[5084,550],[22279,839],[17106,3623],[17247,1216],
    [3346,190],[23845,1027],[3391,707],[19676,793],[5421,3329],[337,124],[5810,303],[3389,3427],[23737,1647],
    [2092,263]
]
notmatches = [
    [13388,707],[151,3492],[15041,3491],[10941,3545],[17,3015],[5085,550],[22898,839],[17788,3623],[16598,1216],
    [190,190],[10961,1027],[11352,3391],[17969,793],[3419,3329],[14943,124],[21733,1008],[1914,303],[3380,3427],
    [23320,1647],[15153,263]
]
random_nomatches = [ # a lot of these won't match up because they are in diffrent clusters
    [2928,707],[21102,3492],[19738,3491],[5908,3545],[17051,3015],[8558,550],[6041,839],[10739,3623],[1858,1216],
    [12399,190],[12569,1027],[14644,3391],[6338,793],[4331,3329]
]

# COMMAND ----------

# MAGIC %md
# MAGIC 
# MAGIC Ideas for better features : 
# MAGIC - claims tend to be later than shipment, so time distance as +/-
# MAGIC - Nectarines/stone fruit - those matches are ok even if not named quite right
# MAGIC - some of the less common used words got cut out of the dataset with the count vectorizers having max features=N, so increase max features
# MAGIC - port of london gateway == london gateway
# MAGIC - neva sheva == 
# MAGIC - port everglades close to port of london gateway, so port is a stopword

# COMMAND ----------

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
        
    out_df = pd.concat(dfs, axis=0).set_index(['ship_idx','claim_idx'])
    
    
    return out_df
x = get_matches_df(matches, notmatches, random_nomatches)
#x = get_matches_df(matches, notmatches)

# COMMAND ----------

variables = ['shipper_distance','vessel_distance','prod_distance','pol_distance','pod_distance','time_distance']
#resampled just to re-order the points so it is easier to see overlap
sns.pairplot(data=x.sample(len(x)),hue='target',vars=variables,)
plt.show()

# COMMAND ----------

# MAGIC %md # Learners
# MAGIC 
# MAGIC Goal is to find pairs that could be coreferent. Then see how many matches by shipment have a coreferent pair
# MAGIC 
# MAGIC You will have a bunch of shipments with identical fields. You will have a bunch of candidate claims. Use the model to predict if they are a match.
# MAGIC 
# MAGIC Once you have you shipments/claim matches, count up how many claims are for each set of identidical shipments (should be less than number of shipments)

# COMMAND ----------

from sklearn.svm import SVC
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, log_loss

from hyperopt import fmin, hp, tpe
from hyperopt import SparkTrials, STATUS_OK

import mlflow
import modAL

X , y = x[variables], x['target']
#break this into train & validation & test as it gets bigger
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.4, random_state=8977)
print(X_train.shape, X_test.shape, y_train.shape, y_test.shape)
svc = SVC(random_state=2342)
svc.fit(X_train,y_train)
y_pred = svc.predict(X_test)
accuracy_score(y_test,y_pred), precision_score(y_test,y_pred),recall_score(y_test,y_pred)

# COMMAND ----------

def train_model(model, params, X_train, y_train, X_test, y_test) : 
    """
    train model & produce output for hyperp opt
    """
    #cross validate since small sample
    model = model(**params).fit(X_train,y_train)
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test,y_pred)
    precision = precision_score(y_test,y_pred)
    recall = recall_score(y_test,y_pred)
    mlflow.log_metric('accuracy',accuracy)
    mlflow.log_metric('precision',precision)
    mlflow.log_metric('recall',recall)
    loss = -accuracy #negative because want to minimize
    return loss

def train_model_svc(params) :
    return {'loss':train_model(SVC, params, X_train, y_train, X_test, y_test), 
           'status':STATUS_OK}
    


    

kernels = ['linear', 'poly', 'rbf','sigmoid']
search_space_svc = {
  'C': hp.loguniform('C', -6, 1),
  'kernel': hp.choice('kernel', kernels)
}


rstate=np.random.RandomState(12345)

best_params_svc = fmin(fn=train_model_svc,
                   space=search_space_svc,
                   algo=tpe.suggest,
                   max_evals=64,
                   trials=SparkTrials(parallelism=8),
                   #rstate=rstate)
                  )
best_params_svc #kernel 2 is best regardless of C in comparison, but did do really well with C=0.29748

# COMMAND ----------

def train_model_lr(params) : 
    return {'loss':train_model(LogisticRegression, params, X_train, y_train, X_test, y_test), 
           'status':STATUS_OK}
penalties = ['l1', 'l2']
search_space_lr = {
    'C':hp.loguniform('C',-6,1),
    'penalty':hp.choice('penalty',penalties),
    'solver':hp.choice('solver',['liblinear','saga']),
    'fit_intercept':hp.choice('fit_intercept',[True,False])
}

best_params_lr = fmin(fn=train_model_lr,
                   space=search_space_lr,
                   algo=tpe.suggest,
                   max_evals=64,
                   trials=SparkTrials(parallelism=8),
                   #rstate=rstate)
                  )
best_params_lr #did as well as SVM, l2 penalty w/ fit intercept & C=0.35233, liblinear solver

# COMMAND ----------

def train_model_dt(params) : 
    params['max_depth'] = int(params['max_depth'])
    params['min_samples_leaf'] = int(params['min_samples_leaf'])
    params['min_samples_split'] = int(params['min_samples_split'])
    return {'loss':train_model(DecisionTreeClassifier, params, X_train, y_train, X_test, y_test), 
           'status':STATUS_OK}

search_space_dt = {
    'criterion':hp.choice('criterion',['gini','entropy']),
    'splitter':hp.choice('splitter',['best','random']),
    'max_depth':hp.quniform('max_depth',1,10,1),
    'min_samples_leaf':hp.quniform('min_samples_leaf',2,10,1),
    'min_samples_split':hp.quniform('min_samples_split',2,10,1)
}


best_params_dt = fmin(fn=train_model_dt,
                   space=search_space_dt,
                   algo=tpe.suggest,
                   max_evals=64,
                   trials=SparkTrials(parallelism=8),
                   #rstate=rstate)
                  )
best_params_dt #did not do well
