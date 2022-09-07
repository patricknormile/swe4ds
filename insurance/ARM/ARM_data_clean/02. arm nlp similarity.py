# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

import nltk
import spacy

arm_shipments = pd.read_pickle(base_dbfs_save_path + '/arm_shipments_mod.pkl')
clms_in = pd.read_pickle(base_dbfs_save_path + '/arm_clms_mod.pkl')

# COMMAND ----------

arm_shipments.head()

# COMMAND ----------

clms_in.head()

# COMMAND ----------

# MAGIC %md # Port of loading clean up

# COMMAND ----------

arm_shipments['POL'] = arm_shipments['POL'].str.lower()
clms_in['POL'] = clms_in['POL'].str.lower().replace({'moin':'puerto moin'})
arm_shipments['product'] = arm_shipments['Product_English'].str.lower()
clms_in['product'] = clms_in['FRUIT'].str.lower()

# COMMAND ----------

top_ports_pol = ['valparaiso','san antonio','puerto moin','paita','callao','puerto caldera','coronel',]
ship_cond_pol = [arm_shipments['POL'] == x for x in top_ports_pol]
arm_shipments['pol_clean'] = np.select(ship_cond_pol, top_ports_pol, 'other')
arm_shipments['pol_clean'].value_counts()

# COMMAND ----------

clm_cond_pol = [clms_in['POL'] == x for x in top_ports_pol]
clms_in['pol_clean'] = np.select(clm_cond_pol, top_ports_pol,'other')
clms_in['pol_clean'].value_counts()

# COMMAND ----------

# MAGIC %md ## Vectorize POL

# COMMAND ----------

pol_shipments = pd.get_dummies(arm_shipments['pol_clean'], prefix='pol')

# COMMAND ----------

# MAGIC %md # Destination

# COMMAND ----------

pod_shipments = arm_shipments[['lat','long']].rename({'lat':'pod_lat','long':'pod_long'}, axis=1)

# COMMAND ----------

pod_shipments['pod_lat'].hist()

# COMMAND ----------

pod_shipments['pod_long'].hist()

# COMMAND ----------

# MAGIC %md ### do something about the nulls

# COMMAND ----------

n = pod_shipments.shape[0]
x_jit,y_jit = np.random.normal(0,0.7,size=n), np.random.normal(0,0.7,size=n)
sns.scatterplot(x=pod_shipments['pod_long']+x_jit, y=pod_shipments['pod_lat']+y_jit)

# COMMAND ----------

# MAGIC %md # Time

# COMMAND ----------

time_shipments = arm_shipments[['date_week','time_upper_bound','ETA - ETD (DIAS)']]
time_shipments['start_day'] = time_shipments['date_week'].dt.dayofyear
time_shipments['end_day'] = time_shipments['time_upper_bound'].dt.dayofyear
time_shipments = time_shipments[['start_day','end_day','ETA - ETD (DIAS)']].rename({'ETA - ETD (DIAS)':'days_transit'},axis=1)

# COMMAND ----------

# MAGIC %md # Goods

# COMMAND ----------

arm_shipments['product'].value_counts()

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
goods_shipments

# COMMAND ----------

# MAGIC %md # Combine all

# COMMAND ----------

df_all = pd.concat([pol_shipments, pod_shipments,time_shipments,goods_shipments], axis=1)
df_all

# COMMAND ----------

# MAGIC %md # Find clusters

# COMMAND ----------

from sklearn.decomposition import PCA
from sklearn.cluster import Birch, OPTICS, DBSCAN
from sklearn.preprocessing import MinMaxScaler, StandardScaler, MaxAbsScaler
cols_in = df_all.columns
mas = MaxAbsScaler()
df_scaled = mas.fit_transform(df_all)
pca = PCA(n_components = 10,random_state=9745)
X = pca.fit_transform(df_scaled)

# COMMAND ----------

# MAGIC %md #Birch
# MAGIC 
# MAGIC creates subclusters using CF tree, then clusters subclusters based on specified alg or hierarchical clustering
# MAGIC 
# MAGIC threshold is a *very* important parameter 

# COMMAND ----------

b0 = Birch(threshold=0.05, branching_factor=20, n_clusters=DBSCAN(min_samples=5, eps=0.25))
b0.fit(X)

# COMMAND ----------

np.unique(b0.labels_)

# COMMAND ----------

pd.Series(b0.labels_).value_counts().sort_index()

# COMMAND ----------

df_all['birch_pca_cluster']=b0.labels_

# COMMAND ----------

df_all.groupby('birch_pca_cluster').mean()

# COMMAND ----------

def clust_dist(clust_field, df, compare_field) :
    plt.figure()
    clstrs = np.unique(df[clust_field])
    for c in clstrs : 
        s = df[df[clust_field]==c][compare_field]
        sns.kdeplot(x=s, )
    plt.show()
clust_dist('birch_pca_cluster',df_all, 'days_transit')

# COMMAND ----------

clust_dist('birch_pca_cluster',df_all, 'goods_grape')

# COMMAND ----------

clust_dist('birch_pca_cluster',df_all, 'pod_lat')

# COMMAND ----------

clust_dist('birch_pca_cluster',df_all, 'pod_long')

# COMMAND ----------

clust_dist('birch_pca_cluster',df_all, 'start_day')

# COMMAND ----------

clust_dist('birch_pca_cluster',df_all, 'end_day')

# COMMAND ----------

clust_dist('birch_pca_cluster',df_all, 'days_transit')

# COMMAND ----------

df_all[df_all['birch_pca_cluster'].isin([26,27,28])]

# COMMAND ----------

sns.scatterplot(data=df_all[df_all['birch_pca_cluster'].isin([26,27,28])], x='pod_long',y='pod_lat',hue='birch_pca_cluster')

# COMMAND ----------

sns.kdeplot(data=df_all[df_all['birch_pca_cluster'].isin([26,27,28])],x='start_day',hue='birch_pca_cluster')

# COMMAND ----------

birch_means=df_all.groupby('birch_pca_cluster').mean()
grape_clusters_certain = [*birch_means[birch_means['goods_grape']==1].index]

# COMMAND ----------

sns.kdeplot(data=df_all[df_all['birch_pca_cluster'].isin(grape_clusters_certain)],x='end_day',hue='birch_pca_cluster')

# COMMAND ----------

sns.scatterplot(data=df_all[df_all['birch_pca_cluster'].isin(grape_clusters_certain)], x='pod_long',y='pod_lat',hue='birch_pca_cluster')

# COMMAND ----------

grape_clusters_certain

# COMMAND ----------

#OPTICS().fit(X)

# COMMAND ----------


