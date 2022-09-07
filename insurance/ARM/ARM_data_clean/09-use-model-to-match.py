# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

# MAGIC %md # Load models and data

# COMMAND ----------

import mlflow
recalc = False 
active_dir = public_dir('arm/assets/active_learning')
if recalc : 
    
    save_path = os.path.join(asset_path, 'fuzzy', 'claim_shipment_cluster_compare.parquet')
    save_path = os.path.join(asset_path, 'fuzzy', 'claim_shipment_all_compare.parquet')
    lookup = pd.read_parquet(os.path.join(asset_path,'arm_claim_membership_lookup'))
    comparison_table = pd.read_parquet(save_path).merge(lookup, how='left', left_on='claim_idx', right_on='index')
    data = comparison_table[comparison_table['client_member']!='Tercero'].drop(['index','cluster','client_member'],axis=1).set_index(['claim_idx','ship_idx'])
    #manually fix nectarine claim
    data.loc[(2449,4003),'prod_distance']=0.

    
    ############### SVM
    svm_model_dir  = "dbfs:/databricks/mlflow-tracking/bfa4bc9e2c39459fa253496aa3e6f3ab/87c568caeeee4ab2ba3223bb84b5bdb1/artifacts/model"
    svm_model_dir  = "dbfs:/databricks/mlflow-tracking/bfa4bc9e2c39459fa253496aa3e6f3ab/87bc44166a1d4bdf95c56695c13ce006/artifacts/model"
    svm_logged_model = 'runs:/87bc44166a1d4bdf95c56695c13ce006/model'#,'runs:/87c568caeeee4ab2ba3223bb84b5bdb1/model'
    with open(os.path.join(active_dir,'svm_model.pkl'), 'rb') as file : 
        svm_pkl = pickle.load(file)
    svm_loaded_model = mlflow.pyfunc.load_model(svm_logged_model)
    svm_predictions = svm_loaded_model.predict(data)
    svm_probas = svm_pkl.predict_proba(data)

    ############### Logistic Regression
    lr_model_dir  = "dbfs:/databricks/mlflow-tracking/bfa4bc9e2c39459fa253496aa3e6f3ab/2d2276227a404e9098496ff6c98beab6/artifacts/model"
    lr_model_dir  = "dbfs:/databricks/mlflow-tracking/bfa4bc9e2c39459fa253496aa3e6f3ab/447a45dbc6f64b6d897bb3ab42e4e556/artifacts/model"
    lr_logged_model = 'runs:/447a45dbc6f64b6d897bb3ab42e4e556/model'#,'runs:/2d2276227a404e9098496ff6c98beab6/model'
    with open(os.path.join(active_dir,'lr_model.pkl'), 'rb') as file : 
        lr_pkl = pickle.load(file)
    lr_loaded_model = mlflow.pyfunc.load_model(lr_logged_model)
    lr_predictions = lr_loaded_model.predict(data)
    lr_probas = lr_pkl.predict_proba(data)

    ############### Decision Tree
    dt_model_dir  = "dbfs:/databricks/mlflow-tracking/bfa4bc9e2c39459fa253496aa3e6f3ab/237d86b66fcf4a97bb98cfd1d96850a5/artifacts/model"
    dt_model_dir  = "dbfs:/databricks/mlflow-tracking/bfa4bc9e2c39459fa253496aa3e6f3ab/00f9d3242d304ccb9a9e94c2c76ec9f9/artifacts/model"
    dt_logged_model = 'runs:/00f9d3242d304ccb9a9e94c2c76ec9f9/model'#,'runs:/237d86b66fcf4a97bb98cfd1d96850a5/model'
    with open(os.path.join(active_dir,'dt_model.pkl'), 'rb') as file : 
        dt_pkl = pickle.load(file)
    dt_loaded_model = mlflow.pyfunc.load_model(dt_logged_model)
    dt_predictions = dt_loaded_model.predict(data)
    dt_probas = dt_pkl.predict_proba(data)
    data['svm_prediction'] = svm_predictions
    data['svm_probas'] = svm_probas[:,1]
    data['lr_prediction'] = lr_predictions
    data['lr_probas'] = lr_probas[:,1]
    data['dt_prediction'] = dt_predictions
    data['dt_probas'] = dt_probas[:,1]
    data['average_proba'] = (data['svm_probas']+data['lr_probas']+data['dt_probas'])/3.
    (data.reset_index().to_parquet(os.path.join(active_dir,'claim_shipment_compare_w_predictions.parquet')))

cluster_results = pd.read_parquet(os.path.join(asset_path, 'fuzzy','shipments_with_claims_optics_clusters_aug19.parquet'))
clms_in = pd.read_parquet(os.path.join(asset_path,'arm_clms_mod_clean_parquet.parquet'))
shipments_in = pd.read_parquet(os.path.join(asset_path,'arm_shipments_mod_clean_parquet.parquet'))
clms_in['type'] = 'claim'
shipments_in['type'] = 'ship'

# COMMAND ----------

# MAGIC %md #Naive probmax algorithm for assigning matches

# COMMAND ----------

compare_data = spark.read.parquet(os.path.join(active_dir,'claim_shipment_compare_w_predictions.parquet').replace('/dbfs','dbfs:'))
def naive_match_probmax(data, field) : 
    """
    using naive maximum likelihood to match shipments
    """
    w = Window().partitionBy('claim_idx').orderBy(col(field).desc())
    columns = [*data.columns]
    df = (data
          .withColumn('rn', f.row_number().over(w))
          .filter(col('rn')==1)
          .select(columns)
         )
    return df
sparkfunc_pd = lambda func, data, field : func(data,field).toPandas()
fields = ['svm_probas','lr_probas','dt_probas','average_proba']
naive_matches = {fld:naive_match_probmax(compare_data,fld) for fld in fields}
naive_matches_pd = {fld:sparkfunc_pd(naive_match_probmax,compare_data,fld) for fld in fields}

# COMMAND ----------

def prob_dist_sample(n=100, model='lr_probas', compare_data=compare_data) : 
    """
    get a random sample of claims and probability of match predicted by model on all shipments
    """
    random_claims = np.random.choice(compare_data.select('claim_idx').distinct().toPandas()['claim_idx'].values, 
                                     size=n,
                                     replace=False)
    compares = (compare_data
                .filter(col('claim_idx').isin([int(x) for x in random_claims]))
                .toPandas()
               )
    outdict = {cn : compares[compares['claim_idx']==cn][model]
              for cn in random_claims}
    return outdict

def plot_random_dist(indict, bins=np.arange(0,1.1,0.1)) : 
    """
    count up how many at each probability threshold
    """
    highest = bins[-1]
    nexthighest = bins[-2]
    in_max, in_next = [],[]
    for k,v in indict.items() : 
        dist = pd.cut(v,bins=bins).value_counts()
        in_max.append(dist.at[highest])
        in_next.append(dist.at[nexthighest])
    return dict(zip(indict.keys(), list(zip(in_max, in_next))))
    
x=plot_random_dist(prob_dist_sample(211,'lr_probas'),np.arange(0.,1.25,0.25))
plt.hist([y[1] for y in [*x.values()]],bins=np.arange(50))
plt.show()

# COMMAND ----------

naive_matches_pd['average_proba']['ship_idx'].value_counts().head(60)

# COMMAND ----------

# MAGIC %md ### Notes
# MAGIC 
# MAGIC  - 461 - all the matches are from Dec 2020, so they should be thrown out
# MAGIC  - 17247 - shipment has 14 Embases, so this checks out
# MAGIC  - 17587 - shipment has 13 Embases
# MAGIC  - 16158 - low probability matches :(
# MAGIC  - 22304 - 3 lines in shipments, but several in claims that appear to be the same shipment (one blackberry shipment thrown in with a bunch of blueberry ones). shipments have different ETA on claim but they were not updated, looking at BOL online they all arrived at the same time
# MAGIC  - 13064 - 11 embases
# MAGIC  - 22847 - Feb 2022 so should probably be throw out (low probability of match)
# MAGIC  - 3335 - 13 equivalent shipments it could be paired with. high probability matches
# MAGIC  - 17542 - 18 equivalent embases, high probability matches
# MAGIC  - 13065 shipper distance is 1? for shipper "one"
# MAGIC  - 120 - a ton of identical shipments
# MAGIC  - 8247 - a ton of identical shipments
# MAGIC  - 20963 - these all match it seems, mid feb but a super late shipment
# MAGIC  - 546 - half claims appear to match, some appear to be a later shipment on a different boat (early Feb) and that half should be removed
# MAGIC  - 13558 - multiple embases
# MAGIC  - 15527 - seems to be all same shipment but multiple claims
# MAGIC  - 1643 - a lot of low probabilitiy errors it seems
# MAGIC  - 15295 - a lot of equivalent shipments
# MAGIC  - 17125 - a lot of equivalent shipments
# MAGIC  - 16849 - a lot of equivalent shipments
# MAGIC  - 17543 - a lot of equivalent shipments

# COMMAND ----------

shipments_in[shipments_in['product']=='mango']

# COMMAND ----------

clms_in[clms_in['ID ARM'].isin(['02200519','03340520','03350520','03360520','03370520','04741120','04751120','04761120','04771120','06560521','06730521'])]

# COMMAND ----------

mango=[int(x) for x in clms_in[clms_in['ID ARM'].isin(['02200519','03340520','03350520','03360520','03370520','04741120','04751120','04761120','04771120','06560521','06730521'])].index]
compare_data.filter((col('claim_idx').isin(mango)) & (col('average_proba')>0.02)).display() # the few mango claims don't match any shipments (claims from 2020)

# COMMAND ----------

def filter_equal(data, location,
                match_fields=['product','POL_clean','shipper_clean','vessel_clean','Destino_final','POD_ETA']) : 
    """
    filter dataframe to records with equivalent matchfields
    use on shipments since many shipments have multiple containers with same data
    """
    match_dict = data[match_fields].loc[location].to_dict()
    logical_and = lambda u,v : (u) & (v)
    filters = [(data[k]==v) for k,v in match_dict.items()]
    matched_data = data[reduce(logical_and,filters)]
    return matched_data

shp = 245#17543 #10461 one example, #4003 nectarine example
filter_equal(shipments_in, shp)#.to_csv(os.path.join(active_dir,'interesting_examples',f'shipments_{shp}.csv'))

# COMMAND ----------

x = naive_matches_pd['svm_probas'][naive_matches_pd['svm_probas']['ship_idx']==shp]
x

# COMMAND ----------

clms_in.loc[x['claim_idx'].values]#.to_csv(os.path.join(active_dir,'interesting_examples',f'claims_{shp}.csv'))

# COMMAND ----------

from dbenv import public_url
print(public_url('arm','assets','active_learning','interesting_examples',f'shipments_{shp}.csv'))
print(public_url('arm','assets','active_learning','interesting_examples',f'claims_{shp}.csv'))

# COMMAND ----------

# MAGIC %md # Filter out bad matches with edge-dates
# MAGIC 
# MAGIC Suspicion that the majority of bad matches are on edge-case dates based on findings above

# COMMAND ----------

from datetime import datetime
def filter_out_bad_matches(data_lookup, max_proba, date_lb, date_ub, data_dictionary = naive_matches_pd) : 
    """
    repeat steps below & create dataframe with filtered out bad matches based on low probability & dates
    """
    data = data_dictionary[data_lookup]
    best_score = data.groupby('claim_idx')[data_lookup].agg('max').rename('max_proba')
    clms_probability = clms_in.merge(best_score, left_index=True, right_index=True)
    data_new = clms_probability[~((clms_probability['max_proba']<max_proba)&((clms_probability['ETA POD:']<date_lb)|(clms_probability['ETA POD:']>date_ub)))]
    match_df = data[data['claim_idx'].isin(data_new.index)]
    return match_df
filter_out_bad_matches('average_proba',0.2,datetime(2021,1,31),datetime(2021,12,31))
proba_fields = ['svm_probas','lr_probas','dt_probas','average_proba']
filter_new_data = {fld : filter_out_bad_matches(fld, 0.2, datetime(2021,1,31),datetime(2021,12,31))
                  for fld in proba_fields}
for k,v in filter_new_data.items() : 
    print(k, v.shape[0])

# COMMAND ----------

filter_new_data['average_proba']

# COMMAND ----------

fld = 'average_proba'
table = naive_matches_pd[fld]
best_score = table.groupby('claim_idx')[fld].agg('max').rename('max_proba')
best_score.hist()

# COMMAND ----------

clms_probability = clms_in.merge(best_score, left_index=True, right_index=True)
fig, ax = plt.subplots(nrows=1,ncols=1,figsize=(10,10))
sns.kdeplot(x='ETA POD:', y='max_proba', data=clms_probability, ax=ax, fill=True, )
plt.show()

# COMMAND ----------

data_new = clms_probability[~((clms_probability['max_proba']<0.2)&((clms_probability['ETA POD:']<'2021-01-31')|(clms_probability['ETA POD:']>'2021-12-31')))]
fig, ax = plt.subplots(nrows=1,ncols=1,figsize=(10,10))
sns.kdeplot(x='ETA POD:', y='max_proba', data=data_new, ax=ax, fill=True, )
plt.show()

# COMMAND ----------

data_new.shape

# COMMAND ----------

# MAGIC %md # Bring claim detail to merge with shipments

# COMMAND ----------

def create_shipment_claim_match_df(match_lookup, match_dictionary=filter_new_data) : 
    """
    create a potential shipment/claim match dataframe
    aggregate over common shipments
    bring in claim matches
    based on the different models
    svm, logreg, dec.tree, average of those
    """
    match_df = match_dictionary[match_lookup]
    clm_fields = ['ESTADO','MONTO RECLAMADO','MONTO RECUPERADO','Cajas:','Kilos:','Monto Siniestro:','Monto Recupero Cliente:',
                  'Monto Recupero Operador:','Costo Inspeción:','Monto Operador:','Monto Aseguradora:','Costo Judicial:']
    match_claims = clms_in[clm_fields] # get numerical fields
    match_claims['clm_line_counter'] = 1 # add a counter
    clms_info_all = match_df.merge(match_claims, left_on='claim_idx',right_index=True) # filter to matched claims
    #claim metrics
    clms_agged_by_ship = pd.pivot_table(clms_info_all.fillna(0), #NaN's causing a problem so fill them with zero
                   index=['ship_idx'],
                   columns=['ESTADO'],
                   values=clm_fields[1:]+['clm_line_counter'],
                   aggfunc='sum',
                   fill_value=0.,
                   margins=True
                  )
    clms_agged_by_ship.columns = ['_'.join(x) for x in clms_agged_by_ship.columns] 
    #claim shipments
    clms_shipments = clms_info_all.groupby('ship_idx')['claim_idx'].agg('unique')
    clms_agged_by_ship = clms_agged_by_ship.merge(clms_shipments,
                                                  left_index=True, 
                                                  right_index=True
                                                 ).rename({'claim_idx':'claims_included'},
                                                          axis=1)
    # bring all together & aggregate
    shipments_with_claims = shipments_in.merge(clms_agged_by_ship, left_index=True, right_index=True, how='left')
    
    clms_func = lambda z : reduce(lambda x,y : ([*x] if not x is np.nan else [np.nan]) + ([*y] if not y is np.nan else [np.nan]), z)
    agg_dict = dict(**{'Emb':np.sum, 'YEAR':'count','index':'unique','claims_included':clms_func},
                    **{x:np.sum for x in clms_agged_by_ship.columns[:-1]})
    out_df = (shipments_with_claims
              .reset_index()
              .groupby(['product','POL_clean','shipper_clean','vessel_clean','Destino_final','POD_ETA'])
              .agg(agg_dict)
              .reset_index()
              .rename({'YEAR':'ship_line_count','index':'shipments_included'},axis=1)
             )
    return out_df
match_dfs = {fld : create_shipment_claim_match_df(fld) for fld in proba_fields}

# COMMAND ----------

from pyspark.sql.types import *


def create_df(lookup) : 
    """
    create a pyspark dataframe to be saved to prod_bronze
    """
    dtypes_tbl = match_dfs[lookup].dtypes
    def schema_field(field) : 
        dtp = dtypes_tbl.loc[field].type
        if dtp is np.int64 : 
            return StructField(field, IntegerType())
        elif dtp is np.float64 : 
            return StructField(field, FloatType())
        elif dtp is np.datetime64 : 
            return StructField(field, TimestampType())
        elif dtp is np.object_ : 
            if field not in ['shipments_included','claims_included'] :
                return StructField(field, StringType())
            else : 
                return StructField(field, ArrayType(IntegerType(),True))
        else : 
            return None
    schema = StructType([schema_field(x) for x in dtypes_tbl.index])
    in_df = match_dfs[lookup].copy()
    in_df['shipments_included'] = pd.Series([list(x) for x in in_df['shipments_included'].values])
    in_df['claims_included'] = pd.Series([list(x) if not isinstance(x,(float,int,np.int64,np.float64)) else [x] for x in in_df['claims_included'].values])
    out_df = spark.createDataFrame(in_df, schema)
    return out_df

#{fld : create_df(fld) for fld in proba_fields}

# COMMAND ----------

# MAGIC %md # Save in personal workspace

# COMMAND ----------

overwrite = False 
if overwrite : 
    dfs = []
    for fld in proba_fields : 
        df = create_df(fld)
        df = df.select([col(x).alias(x.replace(' ','_').replace(':','')) for x in df.columns])
        tbl_name = f"match_df_based_on_{fld}"
        (df
         .write
         .format('delta')
         .mode('overwrite')
         .option("overwriteSchema", "true")
         .option('header','true')
         .save(os.path.join(active_dir,tbl_name))
        )
        dfs.append(df.withColumn('model',lit(fld)))
        print(f"saved {tbl_name}")

    df = reduce(DataFrame.unionAll, dfs)
    tbl_name = "match_df_consolidated"
    (df
     .write
     .format('delta')
     .mode('overwrite')
     .option("overwriteSchema", "true")
     .option('header','true')
     .save(os.path.join(active_dir,tbl_name))
    )
    print(f"saved {tbl_name}")    

# COMMAND ----------

# MAGIC %md # Save in prod_bronze

# COMMAND ----------

overwrite = False
if overwrite : 
    dfs = []
    for fld in proba_fields : 
        df = create_df(fld)
        df = df.select([col(x).alias(x.replace(' ','_').replace(':','')) for x in df.columns])
        tbl_name = f"prod_bronze.arm_match_df_based_on_{fld}"
        (df
         .write
         .format('delta')
         .mode('overwrite')
         .option("overwriteSchema", "true")
         .option('header','true')
         .saveAsTable(tbl_name)
        )
        dfs.append(df.withColumn('model',lit(fld)))
        print(f"saved {tbl_name}")
    tbl_name = "prod_bronze.arm_match_df_consolidated"
    df = reduce(DataFrame.unionAll, dfs)
    (df
     .write
     .format('delta')
     .mode('overwrite')
     .option("overwriteSchema", "true")
     .option('header','true')
     .saveAsTable(tbl_name)
    )
    print(f"saved {tbl_name}")
