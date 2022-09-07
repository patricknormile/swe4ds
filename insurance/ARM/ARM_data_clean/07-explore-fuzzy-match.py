# Databricks notebook source
# MAGIC %pip install geopy

# COMMAND ----------

# MAGIC %run "./arm_config"

# COMMAND ----------

from sklearn.preprocessing import MinMaxScaler
fuzzy_path = public_dir('arm/assets/fuzzy')
fls = files_under(fuzzy_path[5:])

# COMMAND ----------

# MAGIC %md # Pre-Clustering
# MAGIC 
# MAGIC Need to have another version where tercero is filtered out

# COMMAND ----------

# MAGIC %md ### spot check POD to see if any slight mispellings
# MAGIC 
# MAGIC puerto-port?

# COMMAND ----------

asset_path = public_dir('arm/assets')
from datetime import timedelta
arm_shipments = pd.read_pickle(os.path.join(asset_path, 'arm_shipments_mod.pkl'))
arm_shipments['POD_ETA'] = np.where(arm_shipments['POD_ETA'].isna(), arm_shipments['POL_ETD'] + timedelta(days=20), arm_shipments['POD_ETA'])
clms_in = pd.read_pickle(os.path.join(asset_path, 'arm_clms_mod.pkl'))
import nltk
from nltk import word_tokenize
nltk.download('wordnet')
nltk.download('omw-1.4')
from nltk.stem import WordNetLemmatizer
lemmat = WordNetLemmatizer()
def text_process(x) : 
    return (
        x
        .lower()
        .replace('-',' ')
        .replace('.','')
        .replace(',','')
        .replace('\'','')
        .replace('/','')
        .replace('(','')
        .replace(')','')
    )
clms_in['shipper_clean'] = clms_in['Naviera/Aerolínea:'].apply(text_process)
clms_in['operator_clean'] = clms_in['OPERADOR'].apply(text_process).replace({'cool carriers':'cool carrier'})
clms_in['vessel_clean'] = clms_in['NAVE'].apply(text_process)
arm_shipments['shipper_clean'] = arm_shipments['Naviera'].apply(text_process)
arm_shipments['vessel_clean'] = arm_shipments['VESSEL '].apply(text_process)
clms_in['product'] = clms_in['product'].apply(lemmat.lemmatize).replace({'orange':'citrus','lemon':'citrus','clementine':'citrus'})
arm_shipments['product'] = arm_shipments['product'].apply(lemmat.lemmatize)

#clms_in.to_pickle(os.path.join(asset_path,'arm_clms_mod_clean.pkl'))
#arm_shipments.to_pickle(os.path.join(asset_path,'arm_shipments_mod_clean.pkl'))

# COMMAND ----------

clients = pd.read_parquet(os.path.join(tables_dir, 'client_info_table.parquet'))[['ACCIONES','MIEMBRO']]
clients.columns = ['join_field','client_member']
clms_in['join_field'] = clms_in['ACCIONES'].apply(lambda x : '/'.join(x.split('/')[0:3]))
clms_in = clms_in.merge(clients, on='join_field')

# COMMAND ----------

clms_in.drop('geometry',axis=1).to_parquet(os.path.join(asset_path,'arm_clms_mod_clean_parquet.parquet'))
arm_shipments.drop('geometry',axis=1).to_parquet(os.path.join(asset_path,'arm_shipments_mod_clean_parquet.parquet'))

# COMMAND ----------

from datetime import datetime
from geopy.distance import distance
clms_near_2021 = clms_in[clms_in['ETA POD:'].between(datetime(2020,11,15), datetime(2022,2,15))]
clms_near_2021_ucc = clms_near_2021[clms_near_2021['client_member']!='Tercero']


def text_distance(a, b) : 
    """
    text distance of array 
    if equal, distance is zero
    if strict containment ('company a' vs 'new name of org dba company a') then zero
    otherwise, levenshtein distance
    """
    if a == b : 
        out = 0
    elif a in b or b in a : 
        out = 0
    else : 
        out = lev_dist(a, b)
    return out
# vectorize function
td_vec = np.vectorize(text_distance)

def text_distance_eq(a,b) : 
    """
    text distance binary
    considered equal if exact match or strict containment
    otherwise not equal
    """
    if a == b : 
        out = 0.
    elif a in b or b in a : 
        out = 0.
    elif ' ' in a and ' ' in b : 
        wordsa, wordsb = set(' '.split(a)), set(' '.split(b))
        if len(wordsa.intersection(wordsb)) > 0 : 
            out = 0.5
        else : 
            out = 1.
    else : 
        out = 1.
            
    return out

tdeq_vec = np.vectorize(text_distance_eq)

time_dist = lambda x, y : (x - y).days
time_dist_vec = np.vectorize(time_dist)
space_dist_vec = np.vectorize(distance)

# COMMAND ----------

clm_fields = ['operator_clean','vessel_clean','product','POL_clean','POD','ETA POD:','lat','long']
shp_fields = ['shipper_clean','vessel_clean','product','POL_clean','Destino_final','POD_ETA','lat','long']
rename_fields = ['shipper','vessel','product','pol','pod','eta','lat','long']
clms_focus = clms_near_2021[clm_fields].rename(dict(zip(clm_fields,rename_fields)),axis=1)
clms_focus_ucc = clms_near_2021_ucc[clm_fields].rename(dict(zip(clm_fields,rename_fields)),axis=1)
ship_focus = arm_shipments[shp_fields].rename(dict(zip(shp_fields,rename_fields)),axis=1)

# COMMAND ----------

clms_focus['product'].value_counts()

# COMMAND ----------

member_lookup = clms_near_2021.reset_index()[['level_0','client_member']]
member_lookup.columns = ['index','client_member']
member_lookup.to_parquet(os.path.join(asset_path,'arm_claim_membership_lookup'))

# COMMAND ----------

clms_near_2021[clms_near_2021['product']=='avocado']

# COMMAND ----------

arm_shipments[arm_shipments['product']=='avocado']

# COMMAND ----------

# MAGIC %md ## Check exact matches
# MAGIC 
# MAGIC very few

# COMMAND ----------

from functools import reduce
log_or = lambda u, v : (u) | (v)
log_and = lambda u, v : (u) & (v)

def how_many_exact(clm, ship=ship_focus, subset=rename_fields) : 
    """
    how many exact shipment matches for claim
    """
    
    dct = clm.to_dict()
    fltr = [ship[k]==v for k,v in dct.items() if k in subset]
    flt_df = ship[reduce(log_and, fltr)]
    return flt_df.shape[0]
#clms_compare = clms_focus.copy()
#clms_compare['exact_matches'] = clms_compare.apply(how_many_exact, axis=1)
#sub_list = ['shipper','vessel','product','pol','pod']
#clms_compare['exact_matches_subset'] = clms_compare.apply(lambda x : how_many_exact(x, ship_focus, sub_list), axis=1)

# COMMAND ----------

#print(clms_compare['exact_matches'].value_counts().sort_index())

# COMMAND ----------

#print(clms_compare['exact_matches_subset'].value_counts().sort_index())

# COMMAND ----------

#clms_compare[clms_compare['exact_matches_subset']>=1]

# COMMAND ----------

# MAGIC %md ## Custom distance metric

# COMMAND ----------

sub_list = ['shipper','vessel','product','pol','pod']
def custom_distance_metric(r0, r1) : 
    """
    custom distance metric
    precompute for whole dataset to use in clustering alg
    will group claims & shipments together (hopefully)
    """
    
    text_distances = np.array([text_distance_eq(r0[x].values[0], r1[x].values[0]) for x in sub_list])
    days_dist = abs(time_dist(r0['eta'].dt.to_pydatetime()[0],r1['eta'].dt.to_pydatetime()[0]))/365
    latlong_dist = distance((r0['lat'].values[0],r0['long'].values[0]),(r1['lat'].values[0],r1['long'].values[0]))
    out = (np.sum(text_distances) + days_dist + latlong_dist.km/20037.5) / (len(text_distances) + 1 + 1)
    return out

x,y = clms_focus.sample(), ship_focus.sample()
custom_distance_metric(x,y), x, y


# COMMAND ----------

# MAGIC %md ### Sample of similar shipments

# COMMAND ----------

x

# COMMAND ----------

y = ship_focus.sample(500)
cols = [*y.columns]
smpl = [ [y.iloc[i:(i+1)].reset_index(),pd.Series(custom_distance_metric(x, y.iloc[i:(i+1)]),name='dist')] for i in range(len(y))]
out = pd.concat([pd.concat(smpl[i], axis=1,ignore_index=True,) for i in range(len(smpl))], axis=0)
out.columns = ['index'] + cols + ['dist']
out.sort_values('dist').head(10)

# COMMAND ----------

# MAGIC %md # Stack them together

# COMMAND ----------

ship_focus['source']='ship'
clms_focus['source']='claim'
clms_focus_ucc['source']='claim'
df_all = pd.concat([ship_focus,clms_focus], axis=0).reset_index()
df_all_ucc = pd.concat([ship_focus,clms_focus_ucc], axis=0).reset_index()
#np.meshgrid(df_all.values,df_all.values) MemoryError: Unable to allocate 323. GiB for an array with shape (208312, 208312) and data type object

# COMMAND ----------

# MAGIC %md # Add up distance components
# MAGIC 
# MAGIC Go with cosine similarity for text fields
# MAGIC 
# MAGIC create sparse matrix of pairwise similarities
# MAGIC 
# MAGIC this will feed into clustering algorithm as pre-computed distance matrix
# MAGIC 
# MAGIC Save these vectorizations as artifacts or something

# COMMAND ----------

from sklearn.feature_extraction.text import HashingVectorizer, CountVectorizer, TfidfVectorizer
from sklearn.feature_extraction import text
ship_dummies = pd.get_dummies(ship_focus['shipper'])
ship_vectorizer = CountVectorizer(max_features=50)
ship_vec = ship_vectorizer.fit_transform(ship_focus['shipper'])
clmship_vec = ship_vectorizer.transform(clms_focus['shipper'])

ship_stopwords = text.ENGLISH_STOP_WORDS
vessel_stopwords = text.ENGLISH_STOP_WORDS.union({'of','as'})
pod_stopwords = text.ENGLISH_STOP_WORDS.union({'of','port','puerto'})

from sklearn.metrics.pairwise import cosine_similarity, cosine_distances, manhattan_distances, euclidean_distances

# COMMAND ----------

# shipper
ship_vectorizer = CountVectorizer(max_features=70, stop_words=ship_stopwords)
ship_vec = ship_vectorizer.fit_transform(df_all['shipper'])
cs_ship = cosine_similarity(ship_vec, ship_vec, dense_output=False)

# COMMAND ----------

# vessel
vess_vectorizer = CountVectorizer(max_features=200, stop_words=vessel_stopwords)
vess_vec = vess_vectorizer.fit_transform(df_all['vessel'])
cs_vess = cosine_similarity(vess_vec, vess_vec, dense_output=False)

# COMMAND ----------

# product
prod_vectorizer = CountVectorizer(max_features = 80)
prod_vec = prod_vectorizer.fit_transform(df_all['product'])
cs_prod = cosine_similarity(prod_vec, prod_vec, dense_output=False)

# COMMAND ----------

# pol
pol_vec = pd.get_dummies(df_all['pol']).to_numpy()
cs_pol = cosine_similarity(pol_vec, pol_vec, dense_output=False)

# COMMAND ----------

# pod
pod_vectorizer = CountVectorizer(max_features=300, stop_words=pod_stopwords)
pod_vec = pod_vectorizer.fit_transform(df_all['pod'])
cs_pod = cosine_similarity(pod_vec, pod_vec, dense_output=False)

# COMMAND ----------

# time
mn,mx = df_all['eta'].dt.to_pydatetime().min(), df_all['eta'].dt.to_pydatetime().max()
t_vals = (df_all['eta']-mn) / np.timedelta64(1,'D') 
mn, mx = t_vals.min(), t_vals.max()
t_dist = (t_vals / (mx-mn)).to_numpy().reshape(-1,1)
sim_time = manhattan_distances(t_dist, t_dist, )
assert sim_time.min()==0. and sim_time.max()==1.
sim_time = 1 - sim_time

# COMMAND ----------

distance = 1 - ((cs_ship + cs_vess + cs_prod + cs_pol + cs_pod + sim_time) / 6)

# COMMAND ----------

# MAGIC %md if this fails you can probably do multiple dbscan

# COMMAND ----------

from sklearn.cluster import DBSCAN, OPTICS, cluster_optics_dbscan
retrain = False
if retrain : 
    #dbscan = DBSCAN(eps = 0.06,min_samples=10, metric='precomputed')
    #dbscan.fit(distance)
    optics = OPTICS(max_eps=0.5, min_samples=10, metric='precomputed',)
    optics.fit(distance)
    with open(os.path.join(asset_path, 'optics_aug19.p'), 'wb') as file : 
        pickle.dump(optics, file, protocol=pickle.HIGHEST_PROTOCOL)
else : 
    with open(os.path.join(asset_path, 'optics_aug19.p'), 'rb') as file : 
        optics = pickle.load(file)

# COMMAND ----------

reachability = optics.reachability_[optics.ordering_]
space = np.arange(len(distance))
labels = optics.labels_[optics.ordering_]
plt.figure(figsize=(15,9))
plt.plot(space, reachability)
plt.axhline(0.17)
plt.axhline(0.28)
plt.show()

# COMMAND ----------

pd.Series(labels).value_counts()

# COMMAND ----------

eps = np.linspace(0.01, 0.3, num=100)
labels_e = []
for e in eps :
    l = cluster_optics_dbscan(
        reachability=optics.reachability_,
        core_distances=optics.core_distances_,
        ordering=optics.ordering_,
        eps=e
    )
    labels_e.append(l)
    

# COMMAND ----------

[[*x].count(-1) for x in labels_e]

# COMMAND ----------

clstrs = pd.DataFrame(np.array(labels_e).T, 
             columns = [f"label_eps_{round(e,4)}" for e in eps]
            )

# COMMAND ----------

table_all = pd.concat([df_all,clstrs],axis=1, ignore_index=True)
table_all.columns = [*df_all.columns]+[*clstrs.columns]
table_all

# COMMAND ----------

#table_all['label_eps_0.01'].value_counts()

# COMMAND ----------

#table_all['label_eps_0.1608'].value_counts()

# COMMAND ----------

# MAGIC %md ### Ideas
# MAGIC "port" as a stop word
# MAGIC 
# MAGIC more strict on vessel match, eta match
# MAGIC 
# MAGIC later eta ok, earlier eta not ok
# MAGIC 
# MAGIC seems to do well on product match
# MAGIC 
# MAGIC "active learning" - label a bunch & train
# MAGIC 
# MAGIC nectarines in claim -> stone fruit to match shipments

# COMMAND ----------

table_all[table_all['label_eps_0.1608']==92]

# COMMAND ----------

table_all[table_all['label_eps_0.1608']==48]

# COMMAND ----------

table_all.to_parquet(os.path.join(asset_path, 'fuzzy','shipments_with_claims_optics_clusters_aug19.parquet'))
