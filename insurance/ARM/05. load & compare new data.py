# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

# MAGIC %md # Load in tables

# COMMAND ----------

allship_dir = 'dbfs:/FileStore/shared_uploads/pnormile@parsyl.com/arm_data/input_data/INFO_ARM_VESSEL_.csv'.replace('dbfs:','/dbfs')
asset_path = public_dir('arm/assets')
all_clms = pd.read_pickle(os.path.join(tables_dir,'all_claims_info.pkl'))
arm_shipments = pd.read_csv(allship_dir, encoding='UTF-8').iloc[:,:23]
client_info = pd.read_parquet(os.path.join(tables_dir, 'client_info_table.parquet'))

# COMMAND ----------

client_info.head()

# COMMAND ----------

all_clms.head()

# COMMAND ----------

arm_shipments.head()

# COMMAND ----------

# MAGIC %md # Validate number of cases

# COMMAND ----------

all_clms['client_path'] = all_clms['ACCIONES'].apply(lambda x : '/' + '/'.join(x.split('/')[1:3]))
clm_count = all_clms.groupby(['client_path'],as_index=False).agg(count = pd.NamedAgg('ID ARM','count'))
val_tracking = client_info.merge(clm_count, left_on = 'ACCIONES', right_on = 'client_path', how='outer')
print(f"Clients on client page without claims {val_tracking['client_path'].isna().sum()}")
assert val_tracking[val_tracking['client_path'].isna()]['NUMERO DE CASOS'].astype(int).sum() == 0
print("all have zero claims in portal")

# COMMAND ----------

xy = val_tracking[~val_tracking['client_path'].isna()][['NUMERO DE CASOS','count']].astype(int)
x,y = xy['NUMERO DE CASOS'].values, xy['count'].values
def diff(x,y) : return (x-y).sum()
def absdiff(x,y) : return np.abs((x-y)).sum()
def pctdiff(x,y) : return diff(x,y) / x.sum()
def abspctdiff(x,y) : return absdiff(x,y) / x.sum()
fxns = [diff, absdiff, pctdiff, abspctdiff]
resl = [fxn(x,y) for fxn in fxns]
print(f"absolute difference : {resl[0]}")
print(f"absum difference    : {resl[1]}")
print(f"pct difference agg  : {resl[2]}")
print(f"abspct difference   : {resl[3]}")
assert resl[3] < 0.002
val_tracking.loc[xy[x != y].index]

# COMMAND ----------

# MAGIC %md 
# MAGIC # Clean up shipments

# COMMAND ----------

retranslate = False 
from googletrans import Translator
import pickle
Path(public_dir('arm/assets')).mkdir(exist_ok=True)
if retranslate : 
    translate = Translator(service_urls=['translate.google.com'])
    items_esp = [*arm_shipments['Productos'].value_counts().index]
    translated = [translate.translate(text = x,dest='en',src='spanish').text.lower() for x in items_esp]
    translate_map = dict(zip(items_esp,translated))
    translate_map['ARANDANOS'] = 'BLUEBERRIES'
    translate_map['CITRICOS'] = 'CITRUS'
    translated = np.array([*translate_map.values()])

    clms_ref = np.array(list(set(all_clms['Fruta:'].value_counts().index.values).union({'YUCCA','BLUEBERRIES'})))
    def mindist(x) : 
        lev_vec = np.vectorize(lev_dist)
        distance = lev_vec(x, clms_ref)
        index = np.argmin(distance)
        most_sim = clms_ref[index]
        return most_sim


    items_eng_translated_array = np.array(translated)
    find_most_sim = np.vectorize(mindist)
    similar_lookup = dict(zip(items_eng_translated_array, find_most_sim(items_eng_translated_array)))
    span_eng_translate = {k : similar_lookup[v] if lev_dist(v, similar_lookup[v]) < 3 else v for k, v in translate_map.items()}
    span_eng_translate['PALTAS'] = 'AVOCADOS'.lower()
    span_eng_translate['KIWIS'] = 'KIWIFRUIT'.lower()
    span_eng_translate['YUCA'] = 'CASSAVA (SPANISH COMMON NAME YUCA)'.lower()
    span_eng_translate['CAROZOS'] = 'STONE FRUIT'.lower() # should really change all peaches, nectarines, plums together to 'stone fruit'
    span_eng_translate['PLUMS']='STONE FRUIT'.lower()
    span_eng_translate['PLUM, SEE PEACHES AND NECTARINES']='STONE FRUIT'.lower()
    span_eng_translate['NECTARINES']='STONE FRUIT'.lower()
    span_eng_translate['PEACH, PLUM AND NECTARINE PRODUCTION']='STONE FRUIT'.lower()
    span_eng_translate['PEACHES']='STONE FRUIT'.lower()
    span_eng_translate['CANTALOUPES AND MUSKMELONS'] = 'MELON'.lower()
    with open(os.path.join(asset_path, 'translate.pkl'), 'wb') as file : 
        pickle.dump(span_eng_translate,file,protocol=pickle.HIGHEST_PROTOCOL)
else : 
    with open(os.path.join(asset_path, 'translate.pkl'), 'rb') as file : 
        span_eng_translate = pickle.load(file)
arm_shipments['Product_English'] = arm_shipments['Productos'].replace(span_eng_translate)
arm_shipments['POL_ETD'] = pd.to_datetime(arm_shipments.POL_ETD,format='%m/%d/%y')

# COMMAND ----------

coordinate_lookup = pd.read_pickle(os.path.join(asset_path, "coordinate_lookup.pkl"))
shipment_coord_lookup = (coordinate_lookup[coordinate_lookup['source']=='shipments']\
                         .sort_values(['destination','step'], ascending=[True,False])\
                         .set_index('destination')\
                         .groupby(pd.Grouper(level='destination'))\
                         .agg(
                             lat = pd.NamedAgg('lat', lambda x: x[0]),
                             long = pd.NamedAgg('long', lambda x: x[0]),
                             #step = pd.NamedAgg('step', lambda x: x[0])
                         )
                        )
#shipment_coord_lookup = shipment_coord_lookup[~((shipment_coord_lookup['lat']==0) & (shipment_coord_lookup['long']==0))]
clm_coord_lookup = (coordinate_lookup[coordinate_lookup['source']=='claims']\
                         .sort_values(['destination','step'], ascending=[True,False])\
                         .set_index('destination')\
                         .groupby(pd.Grouper(level='destination'))\
                         .agg(
                             lat = pd.NamedAgg('lat', lambda x: x[0]),
                             long = pd.NamedAgg('long', lambda x: x[0]),
                             #step = pd.NamedAgg('step', lambda x: x[0])
                         )
                        )

arm_shipments['Destino_final'] = arm_shipments['Destino_final'].str.lower().str.replace('(','').str.replace(')','')
all_clms['POD'] = all_clms['POD:'].str.lower().str.replace('(','').str.replace(')','')

arm_shipments_loc = arm_shipments.merge(shipment_coord_lookup,
                                        left_on = 'Destino_final',
                                        right_index=True,
                                        how='left'
                                       )
clms_loc = all_clms.merge(clm_coord_lookup,
                         left_on = 'POD',
                         right_index=True,
                         how='left')

# COMMAND ----------

import geopandas as gpd
arm_shipments_loc['geometry'] = gpd.points_from_xy(arm_shipments_loc['long'], arm_shipments_loc['lat'], crs="EPSG:4326").to_crs(epsg=3310)
clms_loc['geometry'] = gpd.points_from_xy(clms_loc['long'], clms_loc['lat'], crs="EPSG:4326").to_crs(epsg=3310)


# COMMAND ----------

# MAGIC %md # POL cleanup

# COMMAND ----------

arm_shipments = arm_shipments_loc.copy()
clms_in = clms_loc.copy()

arm_shipments['POL'] = arm_shipments['POL'].str.lower()
clms_in['POL'] = clms_in['POL:'].str.lower().replace({'moin':'puerto moin'})
arm_shipments['product'] = arm_shipments['Product_English'].str.lower()
clms_in['product'] = clms_in['Fruta:'].str.lower()
ordered_POL = arm_shipments['POL'].value_counts(dropna=False, normalize=True)
top_POL = ordered_POL[ordered_POL >= 0.03].index
arm_shipments['POL_clean'] = np.where(arm_shipments['POL'].isin(top_POL), arm_shipments['POL'],'other')
clms_in['POL_clean'] = np.where(clms_in['POL'].isin(top_POL), clms_in['POL'],'other')
#arm_shipments['POL_clean'].value_counts(), clms_in['POL_clean'].value_counts()

# COMMAND ----------

import logging
#logging.basicConfig(filename=os.path.join(asset_path,'logerrors.log'), level=logging.DEBUG)
def parse_date(x) : 
    try : 
        return pd.to_datetime(x, format='%m/%d/%y %H:%M')
    except : 
        logging.warning(f"{x} couldn't be parsed")
arm_shipments['POD_ETA'] = arm_shipments.POD_ETA.apply(parse_date)

# COMMAND ----------

arm_shipments.dtypes

# COMMAND ----------


# save progress
arm_shipments.to_pickle(os.path.join(asset_path, 'arm_shipments_mod.pkl'))
clms_in.to_pickle(os.path.join(asset_path, 'arm_clms_mod.pkl'))

# COMMAND ----------

# MAGIC %md # Vectorized Shipments
# MAGIC 
# MAGIC to do : add in vessel and naviera

# COMMAND ----------

# MAGIC %md ## POL

# COMMAND ----------

pol_shipments = pd.get_dummies(arm_shipments['POL_clean'], prefix='pol')

# COMMAND ----------

# MAGIC %md ##POD

# COMMAND ----------

pod_shipments = arm_shipments[['lat','long']].rename({'lat':'pod_lat','long':'pod_long'}, axis=1)

# COMMAND ----------

# MAGIC %md ##Day of year

# COMMAND ----------

days = arm_shipments[['POL_ETD','POD_ETA']]
days['days_transit'] = days['POD_ETA'] - days['POL_ETD']
days['POL_ETD'] = days['POL_ETD'].dt.dayofyear
days['POD_ETA'] = days['POD_ETA'].dt.dayofyear

# COMMAND ----------

# MAGIC %md #Goods

# COMMAND ----------

from sklearn.feature_extraction.text import CountVectorizer
cvec = CountVectorizer(decode_error='ignore',
                       ngram_range=(1,2), 
                       max_features = 40,
                       analyzer='word',
                       stop_words='english'
                      )
cvec.fit(arm_shipments['product'])
count_vec_shipment = cvec.transform(arm_shipments['product']).toarray()
names_products = ['goods_' + x for x in cvec.get_feature_names()]
goods_shipments = pd.DataFrame(count_vec_shipment, columns=names_products)
goods_shipments.sum().T

# COMMAND ----------

# MAGIC %md #Combine all features

# COMMAND ----------

df_all = pd.concat([pol_shipments, pod_shipments,days,goods_shipments], axis=1)
df_all

# COMMAND ----------

td_mean = df_all['days_transit'].mean()
df_all['days_transit'] = np.where(~df_all['days_transit'].isna(), 
                                  df_all['days_transit'].dt.days, 
                                  int(round(td_mean.days,0)))
df_all['POD_ETA'] = np.where(~df_all['POD_ETA'].isna(),
                             df_all['POD_ETA'],
                             df_all['POL_ETD'] + df_all['days_transit']
                            )

# COMMAND ----------

# MAGIC %md # Clustering

# COMMAND ----------

assert df_all.isna().sum().sum() == 0
from sklearn.decomposition import PCA
from sklearn.cluster import Birch, OPTICS, DBSCAN, MiniBatchKMeans
from sklearn.preprocessing import MinMaxScaler, StandardScaler, MaxAbsScaler
from sklearn.metrics import silhouette_score, davies_bouldin_score, calinski_harabasz_score
import mlflow
from hyperopt import tpe, hp, fmin,SparkTrials
cols_in = df_all.columns
mas = MaxAbsScaler()
df_scaled = mas.fit_transform(df_all)
pca = PCA(n_components = 10,random_state=9745)
X = pca.fit_transform(df_scaled)

# COMMAND ----------

# MAGIC %md ## Birch

# COMMAND ----------

birch_space = {
    'threshold' : hp.uniform('threshold', 0.001,0.1),
    'branching_factor' : hp.quniform('branching_factor', 5,30,1),
    'min_samples' : hp.quniform('min_samples', 2, 20,1),
    'eps' : hp.uniform('eps', 0.05, 0.5)
}

def create_model(hpo) :
    thrs = hpo['threshold']
    bf = int(hpo['branching_factor'])
    ms = int(hpo['min_samples'])
    eps = hpo['eps']
    b = Birch(threshold = thrs, branching_factor = bf, n_clusters=DBSCAN(min_samples = ms, eps = eps))
    return b

def run_model (hpo) : 
    model = create_model(hpo) 
    with mlflow.start_run() as run : 
        
        model.fit(X)
        labels = model.labels_
        n_labels = len(np.unique(labels))
        pct_outlier = len(labels[labels==-1]) / len(labels)
        sscore = silhouette_score(X, labels)
        model_score = {'score':sscore, 'n_clust':n_labels, 'pct_outlier':pct_outlier}
        mlflow.log_params(hpo)
        mlflow.log_metrics(model_score)
    return sscore
    
    
def track_experiments(run_name, run_model, hpo):
    with mlflow.start_run(run_name=run_name) as run:
        
        # Enable autologging - need to put in the with statement to keep the run id
        mlflow.sklearn.autolog(log_models=True)
        
        model_score = run_model(hpo)
            
        # Log optional params 
        mlflow.log_params(hpo)
        mlflow.log_metrics(model_score)

        return run
#track_experiments('test', run_model, {'threshold':0.05, 'branching_factor':20, 'min_samples':5, 'eps':0.25})

# COMMAND ----------

spark_trials = SparkTrials(parallelism=4)
print('optimization starting')
# Optimize


best_hyperparam = fmin(fn=run_model, 
                       space=birch_space, 
                       algo=tpe.suggest, 
                       max_evals=16, 
                       trials=spark_trials,
                       rstate=np.random.default_rng(42))

print('optimization complete')
best_hyperparam

# COMMAND ----------

b0 = Birch(threshold=0.012, branching_factor=15, n_clusters=DBSCAN(min_samples=7, eps=0.23))
b0.fit(X)
pct_out = lambda x : (x[x==-1]).sum()/len(x)
np.unique(b0.labels_), pct_out(b0.labels_)

# COMMAND ----------

np.unique(b0.subcluster_labels_)

# COMMAND ----------

b0 = Birch(threshold=0.05, branching_factor=20, n_clusters=DBSCAN(min_samples=5, eps=0.25))

# COMMAND ----------

pd.Series(b0.labels_).value_counts().sort_index()

# COMMAND ----------

df_all['birch_pca_cluster']=b0.labels_
df_all.groupby('birch_pca_cluster').mean()

# COMMAND ----------

##### continue... like in here https://dbc-52ae8aa6-0ea9.cloud.databricks.com/?o=817889694835938#notebook/4341732840662248/command/1344921546821621

# COMMAND ----------

# MAGIC %md ## Minibatch k means

# COMMAND ----------

km = MiniBatchKMeans(n_clusters=25)
sss = []
for i in range(5,31) : 
    km = MiniBatchKMeans(n_clusters=i)
    km.fit(X)
    ss = silhouette_score(X, km.labels_)
    sss.append(ss)
plt.plot([*range(5,31)], sss)

# COMMAND ----------

# MAGIC %md # Claims analysis

# COMMAND ----------

clms_in = all_clms.merge(client_info, left_on='client_path', right_on='ACCIONES')
clms_in.head()

# COMMAND ----------

clms_in['PAÍS_x'].value_counts(),clms_in['PAÍS_y'].value_counts() 

# COMMAND ----------

# MAGIC %md ### State & Client Type
# MAGIC 
# MAGIC Very few Gestión Seguros claims

# COMMAND ----------

clms_in.pivot_table(
    columns='TIPO DE CLIENTE',
    index='ESTADO',
    values='client_path',
    aggfunc='count'
)

# COMMAND ----------

client_info['TIPO DE CLIENTE'].value_counts()

# COMMAND ----------

clms_in.NAVE.value_counts()

# COMMAND ----------

clms_in.OPERADOR.value_counts()

# COMMAND ----------

clms_in.CLIENTE.value_counts()

# COMMAND ----------

arm_shipments_loc.Naviera.value_counts()

# COMMAND ----------

# MAGIC %md 
# MAGIC ### Findings
# MAGIC 
# MAGIC monto siniestro pretty much always zero for estado siniestro
# MAGIC 
# MAGIC costo judicial & costo inspecion almost always zero
# MAGIC 
# MAGIC MONTO RECLAMADO and monto recuperado always null for siniestro
# MAGIC 
# MAGIC finalized & paid always historical
# MAGIC 
# MAGIC judicial, recupero, siniestro always main page
# MAGIC 
# MAGIC monto siniestro can be non-zero for siniestro if cause is under investigation (one where it is 27158.46 instead of zero)
# MAGIC 
# MAGIC for JUDICIAL, Costo Inspeción always nonzero/nonnull
# MAGIC 
# MAGIC Finalized - monto siniestro & judicial, operado, insurer often non zero/null

# COMMAND ----------

fields_interested = [x for x in clms_in.columns if 'monto' in x.lower() or 'costo' in x.lower()]
clms = clms_in.copy()
for fld in fields_interested :
    clms[fld+'_zero'] = np.where(clms[fld]==0,1,0)
    clms[fld+'_null'] = np.where(clms[fld].isna(),1,0)
    clms[fld+'_either'] = np.where(clms[fld]==0 | clms[fld].isna(),1,0)
    
gb_fields = ['ESTADO','source','Visita:','Causa Probable:','Tipo de Transporte:',
             'TIPO DE CLIENTE','MIEMBRO','SUCURSAL']

def print_gb_report(clms, gb_fields, fields_interested, sfxs = ['_zero','_null']) : 
    sf = [x+sfx for x in fields_interested for sfx in sfxs]
    for fld in gb_fields : 
        print(clms.groupby(fld)[sf].mean())
        print('\n'*4)
        
print_gb_report(clms, gb_fields, fields_interested)

# COMMAND ----------

print_gb_report(clms, ['ESTADO'], fields_interested, ['_either'])

# COMMAND ----------

clms[[x+'_zero' for x in fields_interested] + [x+'_null' for x in fields_interested]].mean()

# COMMAND ----------

fld_dummies = pd.get_dummies(clms[gb_fields])
corr = fld_dummies.corr()
plt.figure(figsize=(20,20))
sns.heatmap(corr)

# COMMAND ----------

corr

# COMMAND ----------

print_gb_report(clms[clms['ESTADO']=='Siniestro'],gb_fields, fields_interested, ['_zero'])

# COMMAND ----------

clms[(clms['ESTADO']=='Siniestro') & (clms['Causa Probable:']== 'EN INVESTIGACIÓN')][fields_interested]

# COMMAND ----------

print_gb_report(clms[clms['ESTADO']=='Judicial'],gb_fields, fields_interested, ['_either'])

# COMMAND ----------

print_gb_report(clms[clms['ESTADO']=='Finalizado'],gb_fields, fields_interested)

# COMMAND ----------

print_gb_report(clms[clms['ESTADO']=='Pagado'],gb_fields, fields_interested)

# COMMAND ----------

print_gb_report(clms[clms['ESTADO']=='Recupero'],gb_fields, fields_interested)

# COMMAND ----------

print_gb_report(clms[clms['ESTADO']=='Finalizado'],['CLIENTE'], fields_interested, ['_zero'])

# COMMAND ----------

# MAGIC %md 
# MAGIC ### Findings (Cont.)
# MAGIC 
# MAGIC Monto Recupero Operado zero - Monto Reclamado zero
# MAGIC 
# MAGIC Monto Recupero Operado Null - Monto Reclamado Null
# MAGIC 
# MAGIC 
# MAGIC MONTO RECUPERADO null with Monto Operador null & Monto Aseguradora null (often)

# COMMAND ----------

sfs = lambda fields_interested, sfxs : [x+sfx for x in fields_interested for sfx in sfxs]
unq_combos = clms[sfs(fields_interested, ['_zero','_null'])].drop_duplicates()
corr = unq_combos.corr()
plt.figure(figsize=(15,15))
sns.heatmap(corr)
plt.show()

# COMMAND ----------

corr

# COMMAND ----------

from  scipy.cluster.hierarchy import dendrogram, linkage, fcluster
plt.figure(figsize=(15,15))
lnk = linkage(unq_combos, 'complete', metric='hamming')
dgrm = dendrogram(lnk)
plt.show()

# COMMAND ----------

clstrs5 = fcluster(lnk, t = 5, criterion='maxclust')
clstrs3 = fcluster(lnk, t = 3, criterion='maxclust')
clstrs4 = fcluster(lnk, t = 4, criterion='maxclust')
unq_combos['cluster5'] = clstrs5
unq_combos['cluster4'] = clstrs4
unq_combos['cluster3'] = clstrs3
unq_combos

# COMMAND ----------

unq_combos.groupby('cluster5').mean()

# COMMAND ----------

clms[sfs(fields_interested, ['_zero','_null'])]

# COMMAND ----------

#make this a function for other values
group_lookup = {tuple(x[:-1]):x[-1] for x in unq_combos.loc[:,:'cluster5'].values}

clms['cluster5'] = clms[sfs(fields_interested, ['_zero','_null'])].apply(lambda x : group_lookup[tuple(x)], axis=1)

# COMMAND ----------

def count_by(clms, gb, sf, agg=len) : 
    return clms.groupby(gb)[sf].agg(agg)

count_by(clms[clms['cluster5']==1],['ESTADO'], 'Unnamed: 0')

# COMMAND ----------

count_by(clms[clms['cluster5']==2],['ESTADO'], 'Unnamed: 0')

# COMMAND ----------

count_by(clms[clms['cluster5']==3],['ESTADO'], 'Unnamed: 0')

# COMMAND ----------

count_by(clms[clms['cluster5']==4],['ESTADO'], 'Unnamed: 0')

# COMMAND ----------

count_by(clms[clms['cluster5']==5],['ESTADO'], 'Unnamed: 0')

# COMMAND ----------

[count_by(clms[clms['cluster5']==i],['TIPO DE CLIENTE'], 'Unnamed: 0') for i in range(1,6)]

# COMMAND ----------

# MAGIC %md 
# MAGIC 
# MAGIC ### Interpretation
# MAGIC 
# MAGIC   - Cluster 1 : Siniestro cluster (sometimes finalized) Monto Recupero Operador:_null, MONTO RECUPERADO_null, MONTO RECLAMADO_null, Monto Aseguradora:_null, Monto Operador:_null
# MAGIC   - Cluster 2 : similar to cluster one but finalized & recupero. Lots of nulls. splits finalized between 1 & 2
# MAGIC   - Cluster 3 : lots of non-null fields (mostly pagado status) paid and sometimes gestion seguros clients
# MAGIC   - Cluster 4 : similar to 3 but with more zero valued fields - paid and only recupero clients
# MAGIC   - Cluster 5 : MONTO RECUPERADO_zero, Monto Operador:_zero, Monto Aseguradora:_zero mostly judicial, recupero clients

# COMMAND ----------

clms['ESTADO'].value_counts()

# COMMAND ----------

# MAGIC %md # Client level analysis, Boat Level

# COMMAND ----------

def pd_keycheck(df, keyfld:'list[str]',sf:str) : 
    out = (
        df
        .groupby(keyfld, as_index=False)
        .agg(counts=pd.NamedAgg(sf,'count'))
        .sort_values('counts',ascending=False)
    )
    return out[out['counts']>1]

# COMMAND ----------

(
    pd_keycheck(clms[['CLIENTE','Cliente:']].drop_duplicates(), ['CLIENTE'],'Cliente:'),
    pd_keycheck(clms[['CLIENTE','Cliente:']].drop_duplicates(), ['Cliente:'],'CLIENTE')
)

# COMMAND ----------

arm_shipments[['Naviera','VESSEL ']]

# COMMAND ----------

clms[['NAVE','Naviera/Aerolínea:','OPERADOR']]

# COMMAND ----------

(
    pd_keycheck(clms[['Naviera/Aerolínea:','OPERADOR']].drop_duplicates(), ['Naviera/Aerolínea:'],'OPERADOR'), 
    pd_keycheck(clms[['OPERADOR','Naviera/Aerolínea:']].drop_duplicates(), ['OPERADOR'],'Naviera/Aerolínea:')
)

# COMMAND ----------

arm_shipments['Naviera'].value_counts()

# COMMAND ----------

clms['OPERADOR'].value_counts()

# COMMAND ----------

horti = clms[(clms['CLIENTE']=='HORTIFRUT PERU S.A.C.') | (clms['CLIENTE']=='HORTIFRUT S.A')]
horti[fields_interested].describe()

# COMMAND ----------

clms[(clms['CLIENTE']=='HORTIFRUT PERU S.A.C.') | (clms['CLIENTE']=='HORTIFRUT S.A')].shape[0]*0.3
528*0.3, 134*0.3

# COMMAND ----------

horti.pivot_table(index='ESTADO',columns='CLIENTE', aggfunc=len,values='MONTO RECLAMADO')

# COMMAND ----------

horti.groupby(['ESTADO'])[fields_interested].describe().T

# COMMAND ----------

horti['ESTADO'].value_counts()

# COMMAND ----------

clms['CLIENTE'].value_counts()

# COMMAND ----------

horti.columns

# COMMAND ----------

horti['Referencia Aseguradora:'].value_counts(), horti['Aseguradora:'].value_counts(), horti['REF. ASEGURADORA'].value_counts()

# COMMAND ----------

horti['Recibidor:'].value_counts(dropna=False)

# COMMAND ----------

clms['TIPO DE CLIENTE'].value_counts()
