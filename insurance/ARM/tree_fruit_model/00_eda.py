# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

model_use = 'average_proba'
# use silver table
match_df = spark.read.format('delta').table('prod_bronze.arm_match_df_consolidated')
clms_in = spark.read.format('delta').table('prod_bronze.arm_claims_complete_cleaned')
ship_in = spark.read.format('delta').table('prod_bronze.arm_shipments_excel_source_cleaned')

# COMMAND ----------

clms_in.display()
ship_in.display()

# COMMAND ----------

match_df.display()

# COMMAND ----------

sumname = lambda x : f.sum(x).alias(x)
sumind = lambda x : f.sum(f.when(col(x) > 0, lit(1)).otherwise(lit(0))).alias(x+'_gt0')
cnt = lambda x : f.count(x).alias('row_count')
counter_fields = match_df.columns[-7:-1]
aggs = ([sumname('Emb'),sumname('ship_line_count'),cnt('ship_line_count')] +
        [sumname(x) for x in counter_fields] + [sumind(x) for x in counter_fields])
(match_df
 .filter(col('model')==model_use)
 .groupBy('product')
 .agg(*aggs)
 .sort(col('row_count').desc())
 .withColumn('paid_claim_rate', col('clm_line_counter_Pagado_gt0')/col('row_count'))
 .withColumn('recuperate_claim_rate', col('clm_line_counter_Recupero_gt0')/col('row_count'))
 .display()
)

# COMMAND ----------

(match_df
 .filter(col('model')==model_use)
 .groupBy('product')
 .agg(*aggs)
 .sort(col('row_count').desc())
 .agg(f.sum('clm_line_counter_All'), f.sum('clm_line_counter_All_gt0'),
      f.sum('clm_line_counter_Finalizado_gt0'),f.sum('clm_line_counter_Judicial_gt0'),
      f.sum('clm_line_counter_Siniestro_gt0'),
      f.sum('clm_line_counter_Pagado_gt0'),f.sum('clm_line_counter_Recupero_gt0'),
      f.sum('Emb'),f.sum('ship_line_count'),f.sum('row_count'))
 .collect()
) 
# 244 / 9472 ~= 2.5%
# 104 / 9472 ~= 1.1% (pagado y recupero)
# 180 / 9472 ~= 1.9% (not finalizado) # note could have multiple values
# highly imbalanced, might want to predict partial claim then severity of claim

# COMMAND ----------

ship_pd = pd.read_parquet(os.path.join(asset_path,'arm_shipments_mod_clean_parquet.parquet'))
ship_pd['Atmosfera'].value_counts(dropna=False)

# COMMAND ----------

def float_convert(x) : 
    try : 
        return float(x)
    except : 
        return None
ship_pd['tempnew'] = ship_pd['Temp'].apply(float_convert)

# COMMAND ----------

ship_pd.groupby(['Atmosfera'],dropna=False)['tempnew','Vent','CO2','O2'].describe().T

# COMMAND ----------

ship_pd.groupby(['product'],dropna=False)['tempnew','Vent','CO2','O2'].describe()

# COMMAND ----------

# MAGIC %md # Need to find a way to inject these into matched table

# COMMAND ----------

match_pd = (match_df
            .filter(col('model')==model_use)
            .withColumnRenamed('MONTO_RECLAMADO_All','claim_amount')
            .withColumn('clm_paid',f.when(col('clm_line_counter_Pagado')>0,lit(1)).otherwise(lit(0)))
            .withColumn('clm_recoup',f.when(col('clm_line_counter_Recupero')>0,lit(1)).otherwise(lit(0)))
            .withColumn('clm_insurance_paid', f.when((col('clm_paid')>0)|(col('clm_recoup')>0),lit(1)).otherwise(lit(0)))
            .withColumn('clm_not_rej',
                        f.when((
                            (col('clm_line_counter_Recupero')>0) | 
                            (col('clm_line_counter_Pagado')>0) | 
                            (col('clm_line_counter_Judicial')>0) | 
                            (col('clm_line_counter_Siniestro')>0)
                        ), 
                            lit(1)
                        ).otherwise(lit(0))
                       )
            .withColumn('clm_any',
                        f.when((
                            (col('clm_line_counter_Recupero')>0) | 
                            (col('clm_line_counter_Pagado')>0) | 
                            (col('clm_line_counter_Judicial')>0) | 
                            (col('clm_line_counter_Siniestro')>0) | 
                            (col('clm_line_counter_Finalizado')>0)
                        ),
                            lit(1)
                        ).otherwise(lit(0))
                       )
            .select(['product','POL_clean','shipper_clean','vessel_clean','Destino_final','POD_ETA','Emb','ship_line_count',
                    'clm_paid','clm_recoup','clm_insurance_paid','clm_not_rej','clm_any'])
            .toPandas()
           )
match_pd.describe()

# COMMAND ----------

_=match_pd.groupby(['shipper_clean'])['clm_not_rej'].mean()
plt.bar(range(len(_)),_.values)
plt.xticks(range(len(_)),_.index,rotation=90)
plt.show()

# COMMAND ----------

_ = match_pd.groupby(['product'])['clm_not_rej'].mean()
plt.bar(range(len(_)),_.values)
plt.xticks(range(len(_)),_.index,rotation=90)
plt.show()

# COMMAND ----------

match_pd.groupby(match_pd['POD_ETA'].dt.month)['clm_not_rej'].mean().plot()

# COMMAND ----------

match_pd

# COMMAND ----------

match_pd = (match_df
            .filter(col('model')==model_use)
            .withColumnRenamed('MONTO_RECLAMADO_All','claim_amount')
            .withColumn('clm_paid',f.when(col('clm_line_counter_Pagado')>0,lit(1)).otherwise(lit(0)))
            .withColumn('clm_recoup',f.when(col('clm_line_counter_Recupero')>0,lit(1)).otherwise(lit(0)))
            .withColumn('clm_insurance_paid', f.when((col('clm_paid')>0)|(col('clm_recoup')>0),lit(1)).otherwise(lit(0)))
            .withColumn('clm_not_rej', #binary indicator if paid or still in process
                        f.when((
                            (col('clm_line_counter_Recupero')>0) | 
                            (col('clm_line_counter_Pagado')>0) | 
                            (col('clm_line_counter_Judicial')>0) | 
                            (col('clm_line_counter_Siniestro')>0)
                        ), 
                            lit(1)
                        ).otherwise(lit(0))
                       )
            .withColumn('clm_any',#binary indicator if claim opened at all
                        f.when((
                            (col('clm_line_counter_Recupero')>0) | 
                            (col('clm_line_counter_Pagado')>0) | 
                            (col('clm_line_counter_Judicial')>0) | 
                            (col('clm_line_counter_Siniestro')>0) | 
                            (col('clm_line_counter_Finalizado')>0)
                        ),
                            lit(1)
                        ).otherwise(lit(0))
                       )
            .select(['product','POL_clean','shipper_clean','vessel_clean','Destino_final','POD_ETA','Emb','ship_line_count',
                    'clm_paid','clm_recoup','clm_insurance_paid','clm_not_rej','clm_any',
                    'clm_line_counter_Pagado','clm_line_counter_Recupero','clm_line_counter_Judicial','clm_line_counter_Siniestro','clm_line_counter_All',#claim frequency
                    'claim_amount'])
            .toPandas()
           )
match_pd

# COMMAND ----------

# MAGIC %md # Credibility

# COMMAND ----------

def mean_of_product(product, data=match_pd) : 
    """
    calcualte mean of frequency for given product
    """
    fltr = (data['product']==product)
    mean = (data[fltr]['clm_line_counter_All'].sum() / data[fltr]['Emb'].astype(float).sum())
    #previous (data[fltr]['clm_line_counter_All'] / data[fltr]['Emb'].astype(float)).mean()
    return mean
    
def estimate_of_mean_resample(product, data, n=1000) : 
    """
    resample values of certain product and calculate mean to see distribution of mean
    """
    outs = np.zeros(n)
    data_new = data[data['product']==product]
    for i in range(n) : 
        data_resample = data_new.sample(len(data_new), replace=True)
        mean = mean_of_product(product, data_resample)
        outs[i] = mean
    return outs
cit_mean = mean_of_product('citrus')
cit_means = estimate_of_mean_resample('citrus', match_pd)
(np.abs(cit_means - cit_mean )<= 0.1 * cit_mean).sum() / 1000.

for frt in ['apple','avocado','banana','blueberry','cherry','citrus','grape','kiwifruit','pineapple','plum'] :
    frt_mean = mean_of_product(frt)
    frt_means = estimate_of_mean_resample(frt,match_pd)
    prob_within_10 = (np.abs(frt_means - frt_mean )<= 0.1 * frt_mean).sum() / 1000.
    print(f"{frt} probability within 10% of mean {round(frt_mean,3)} : {round(prob_within_10*100,1)}%")

# COMMAND ----------

match_pd['clm_line_not_rej'] = match_pd['clm_line_counter_Pagado'] + match_pd['clm_line_counter_Recupero'] + match_pd['clm_line_counter_Judicial'] + match_pd['clm_line_counter_Siniestro']
lambd = match_pd['clm_line_not_rej'].mean()
obs = match_pd['clm_line_not_rej'].value_counts().sort_index()
from scipy.stats import poisson, chisquare
exp = poisson.pmf(obs.index, lambd) * obs.sum()
chisquare(obs, exp)

# COMMAND ----------

all_locations = match_pd['Destino_final'].value_counts().index

# COMMAND ----------

match_pd['product'].value_counts()

# COMMAND ----------

import requests, time
recreate_geocode = False

def get_coords_city(city_name) : 
    """
    use nominatim to search a name in maps & parse first value coordinates
    """
    query_uri = f"https://nominatim.openstreetmap.org/search?q={city_name.replace(' ','+')}&format=geocodejson"
    api_req = requests.get(query_uri).json()
    coords = api_req['features'][0]['geometry']['coordinates']
    time.sleep(0.95)
    return coords
def get_coords_attempt(city_name) : 
    try : 
        return get_coords_city(city_name)
    except :
        pass

if recreate_geocode : 
    location_name_use = [x + (' port' if 'port' not in x else '') for x in all_locations]
    location_lookup = {x:[y,get_coords_attempt(y)] for x,y in zip(all_locations,location_name_use)}
    with open(os.path.join(asset_path,'geocode_lookup.pkl'),'wb') as file : 
        pickle.dump(location_lookup,file,protocol=pickle.HIGHEST_PROTOCOL)
with open(os.path.join(asset_path,'geocode_lookup.pkl'),'rb') as file : 
    location_lookup = pickle.load(file) # note: this is terrible. hong kong, shanghai, long beach are waaaaayy off

# COMMAND ----------

region_dict = ship_in.select('Destino_final','Region_POD').dropDuplicates(['Destino_final']).toPandas().set_index('Destino_final').to_dict()['Region_POD']
match_pd['region'] = match_pd['Destino_final'].replace(region_dict).replace({'Novorossiysk':'Rusia','Brasil':'Costa Este Sud America'})
match_pd['region'].value_counts()

# COMMAND ----------

_ = match_pd.groupby(['region'])['clm_not_rej'].mean()
plt.bar(range(len(_)),_.values)
plt.xticks(range(len(_)),_.index,rotation=90)
plt.show()

# COMMAND ----------

_ = match_pd.groupby(['region'])['clm_line_not_rej'].mean()
plt.bar(range(len(_)),_.values)
plt.xticks(range(len(_)),_.index,rotation=90)
plt.show()

# COMMAND ----------

x = match_pd['product'].value_counts(normalize=True)
product_replace = dict(zip(x.index,np.where(x.cumsum()<0.9,x.index,'other')))
v = match_pd['POD_ETA'].astype(int)
match_pd['time'] = (v - v.min()) / (v.max() - v.min())
match_pd['product_new'] = match_pd['product'].replace(product_replace)

# COMMAND ----------

import statsmodels.api as sm
import statsmodels.formula.api as smf
#poiss_model = sm.GLM(match_pd['clm_line_not_rej'], match_pd, family=sm.families.Gamma())
poiss_model = smf.glm('clm_line_not_rej ~ product_new + region + Emb + time', data=match_pd,family=sm.families.Poisson()).fit()
negbinom_model = smf.glm('clm_line_not_rej ~ product_new + region + Emb + time', data=match_pd,family=sm.families.NegativeBinomial()).fit()

# COMMAND ----------

# MAGIC %md #model
# MAGIC 
# MAGIC should region be collapsed even further? 
# MAGIC 
# MAGIC product collapsed even further?
# MAGIC 
# MAGIC hmmmmm
# MAGIC 
# MAGIC 
# MAGIC Use GLM model to determine if coefficients are statistically significant & how many variables to add. It appears adding more variables reduces deviance, MAE, etc. even though some vairables are not statistically significant (Kion, many of the regions with no claims, etc.)

# COMMAND ----------

poiss_model.summary()

# COMMAND ----------

negbinom_model.summary()

# COMMAND ----------

x=pd.cut(match_pd['time'],10)
y=match_pd['clm_line_not_rej']
y=match_pd.groupby(x)['clm_line_not_rej'].mean()
#plt.figure(figsize=(10,10))
#sns.violinplot(x=x,y=y)
sns.barplot(x=y.index,y=y)

# COMMAND ----------

poiss_model = smf.glm('clm_line_not_rej ~ product_new + Emb + time', data=match_pd,family=sm.families.Poisson()).fit()
negbinom_model = smf.glm('clm_line_not_rej ~ product_new + Emb + time', data=match_pd,family=sm.families.NegativeBinomial()).fit()
poiss_model.summary()

# COMMAND ----------

negbinom_model.summary()

# COMMAND ----------

# MAGIC %md 
# MAGIC # Modelling approaches
# MAGIC 
# MAGIC * GLM model 
# MAGIC   * add features (product, region, time, loads) and check performance
# MAGIC   * Poisson/Neg binom model & at least 1 claim model
# MAGIC * Other models 
# MAGIC   * nonlinear (boosted trees)

# COMMAND ----------

# MAGIC %md 
# MAGIC ## GLM with intercept only

# COMMAND ----------

pd.get_dummies(match_pd['product'],prefix='product').sum().sort_values(ascending=False).cumsum()
top_prods = match_pd['product'].value_counts().iloc[:14].index
top_prods_lists = {i : [*match_pd['product'].value_counts().iloc[:i].index] for i in range(1, 17)}
top_reg_lists = {i : [*match_pd['region'].value_counts().iloc[:i].index] for i in range(1, 17)}
prod_dums = pd.get_dummies(match_pd['product'],prefix='product')
reg_dums = pd.get_dummies(match_pd['region'],prefix='region')

def top_cat_feats(prod_i, reg_j) : 
    """
    get top features for products (i) and regions (j) from prod_dums and reg_dums
    """
    assert prod_i in range(1, 17), 'invalid prod_i'
    assert reg_j in range(1, 17), 'invalid reg_j'
    prod_cols = ['product_' + x for x in top_prods_lists[prod_i]]
    reg_cols = ['region_' + x for x in top_reg_lists[reg_j]]
    dums_prod, dums_reg = prod_dums[prod_cols], reg_dums[reg_cols]
    return dums_prod, dums_reg

from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score,roc_auc_score,log_loss,precision_score,recall_score,\
f1_score,balanced_accuracy_score,mean_absolute_error,mean_poisson_deviance,mean_tweedie_deviance,mean_squared_error

class GLMModel() : 
    
    def __init__(self, prod_i, reg_j, emb, time, family, endog_column='clm_line_not_rej', random_state=81249) : 
        """
        create model with i products, j regions, in(ex)clude embarques, in(ex)clude time
        """
        assert (prod_i in range(1,17)) | (prod_i == False) | (prod_i is None), 'invalid prod_i'
        assert (reg_j in range(1,17)) | (reg_j == False) | (reg_j is None), 'invalid reg_j'
        assert (isinstance(emb, bool)) | (emb is None), 'invalid emb'
        assert (isinstance(time, bool)) | (time is None), 'invalid time'
        assert endog_column in ['clm_line_not_rej','clm_not_rej','clm_paid','clm_recoup','clm_insurance_paid','clm_any','clm_line_counter_All']
        
        self.prod_i = prod_i if (prod_i in range(1,17)) else 16
        self.reg_j = reg_j if (reg_j in range(1,17)) else 16
        self.emb_ind, self.time_ind = emb if (emb is not None) else False, time if (time is not None) else False
        self.family = family
        
        #endog 
        self.data_endog = match_pd[endog_column]
        # build exog table
        data_exog_list = []
        dums_prod, dums_reg = top_cat_feats(self.prod_i, self.reg_j)
        if prod_i in range(1,17) : 
            data_exog_list.append(dums_prod)
        if reg_j in range(1,17) : 
            data_exog_list.append(dums_reg)
        if self.emb_ind : 
            data_exog_list.append(match_pd['Emb'])
        if self.time_ind : 
            data_exog_list.append(match_pd['time'])
        
        
        try : 
            self.data_exog = pd.concat(data_exog_list, axis=1)
        except ValueError : 
            self.data_exog = np.ones(len(self.data_endog))
        
        
        
        # split
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(self.data_exog, 
                                                                                self.data_endog, 
                                                                                test_size=0.3, 
                                                                                random_state=random_state)
        
        self.model = sm.GLM(self.y_train, self.X_train, family=self.family).fit()
        
        
    
    
    def summary(self) : 
        return self.model.summary()
    
    def score(self) : 
        y_pred = self.model.predict(self.X_test)
        mpd = mean_poisson_deviance(self.y_test, y_pred)
        mae = mean_absolute_error(self.y_test, y_pred)
        mse = mean_squared_error(self.y_test, y_pred)
        return mpd, mae, mse
        
x=GLMModel(10, 4, True, True,sm.families.Poisson(),'clm_line_not_rej')
x.score()

# COMMAND ----------

x=GLMModel(False,False,False,False,sm.families.Poisson(),'clm_line_counter_All')
x.model.deviance

# COMMAND ----------

from itertools import product
def model_all_reg(target='clm_line_not_rej') : 
    """
    build df to capture all parameters
    """
    prods = [False] + [*range(1,17)]
    regions = [False] + [*range(1,17)]
    embs = [False, True]
    times = [False, True]
    fams = ['poisson','negbinom']
    fams_lookup = {'poisson':sm.families.Poisson(),'negbinom':sm.families.NegativeBinomial()}
    data_list = []
    for i,j,e,t,f in product(prods, regions, embs, times, fams) : 
        data_row = [i,j,e,t,f]
        model = GLMModel(i,j,e,t,fams_lookup[f], target)
        mpd,mae,mse = model.score()
        dev = model.model.deviance
        aic = model.model.aic
        bic = model.model.bic
        chi2 = model.model.pearson_chi2
        data_row.append(mpd)
        data_row.append(mae)
        data_row.append(mse)
        data_row.append(dev)
        data_row.append(aic)
        data_row.append(bic)
        data_row.append(chi2)
        data_list.append(data_row)
    cols = ['products','regions','embarque','time','family','mean_poisson_dev','mae','mse','deviance','aic','bic','chi_suqare']
    df = pd.DataFrame(data_list,columns=cols)
    return df
df = model_all_reg('clm_line_counter_All')

# COMMAND ----------

df

# COMMAND ----------

sns.scatterplot(data=df[(df['embarque'])&(df['time'])],x='products',y='deviance',hue='family')

# COMMAND ----------

sns.scatterplot(data=df[(df['embarque'])&(df['time'])],x='regions',y='deviance',hue='family')

# COMMAND ----------

sns.scatterplot(data=df,x='products',y='mae',hue='family')

# COMMAND ----------

sns.scatterplot(data=df[(~df['embarque'])&(df['time'])],x='regions',y='mae',hue='family')

# COMMAND ----------

sns.scatterplot(data=df[(df['embarque'])&(~df['time'])],x='regions',y='mae',hue='family')

# COMMAND ----------

sns.scatterplot(data=df[(df['embarque'])&(df['time'])],x='regions',y='mae',hue='family')

# COMMAND ----------

sns.scatterplot(data=df[(~df['embarque'])&(df['time'])],x='products',y='mae',hue='family')

# COMMAND ----------

sns.scatterplot(data=df[(df['embarque'])&(~df['time'])],x='products',y='mae',hue='family')

# COMMAND ----------

sns.scatterplot(data=df[(df['embarque'])&(df['time'])],x='products',y='mae',hue='family')

# COMMAND ----------

df[(df['embarque'])&(df['time'])]

# COMMAND ----------

x = GLMModel(13,11,True,True,sm.families.NegativeBinomial())
x.summary()

# COMMAND ----------

x.score()

# COMMAND ----------

# MAGIC %md # gradient boosting regressor 
# MAGIC 
# MAGIC does much better even with no hyperparameter tuning

# COMMAND ----------

from sklearn.ensemble import HistGradientBoostingRegressor
r = HistGradientBoostingRegressor(loss='poisson')
r.fit(x.X_train,x.y_train)
y_pred = r.predict(x.X_test)
mean_absolute_error(x.y_test, y_pred)

# COMMAND ----------

test_df = x.X_test.copy()
test_df['actual'] = x.y_test
test_df['pred'] = y_pred
test_df['pred'].hist(bins=500)
plt.xlim((0,0.3))
plt.show()

# COMMAND ----------

sns.scatterplot(data=test_df,x='Emb',y='pred')

# COMMAND ----------

test_df[test_df['pred']>1].sort_values('pred',ascending=False)

# COMMAND ----------

# MAGIC %md
# MAGIC # Severity
# MAGIC 
# MAGIC fill zero claim amounts with mean or something
# MAGIC 
# MAGIC or maybe not because you don't have a lot of credible data
# MAGIC 
# MAGIC Going to ignore this for now since the data is low quality

# COMMAND ----------

(match_pd[(match_pd['clm_line_counter_All']>0)&(match_pd['claim_amount']==0)].shape, # claims with zero amount - many finalized (deny) or siniestro (investigating)
match_pd[(match_pd['clm_line_counter_All']>0)&(match_pd['claim_amount']>0)].shape)

# COMMAND ----------

match_pd[(match_pd['clm_line_counter_All']>0)&(match_pd['claim_amount']>0)]['claim_amount'].hist()

# COMMAND ----------

match_pd[(match_pd['clm_line_counter_All']>0)&(match_pd['claim_amount']>0)]['claim_amount'].min(),match_pd[(match_pd['clm_line_counter_All']>0)&(match_pd['claim_amount']>0)]['claim_amount'].max()

# COMMAND ----------

exdf = match_pd[(match_pd['clm_line_counter_All']>0)&(match_pd['claim_amount']==0)]
exdf['clm_line_counter_Siniestro'].value_counts()

# COMMAND ----------

# MAGIC %md # Additional data
# MAGIC 
# MAGIC Use bigger table from expanded dataset

# COMMAND ----------

match_expand = spark.read.table('prod_bronze.arm_match_df_expanded').filter(col('model')=='average_proba')

# COMMAND ----------

match_expand.display()

# COMMAND ----------

match_pd_big = match_expand.toPandas()
np.average(match_pd_big['clm_line_counter_All_rate'])

# COMMAND ----------

match_pd_big['Emb'].value_counts()

# COMMAND ----------

match_pd_big['Equipo'].value_counts(dropna=False)

# COMMAND ----------

match_pd_big['Atmosfera'].value_counts(dropna=False)

# COMMAND ----------

from sklearn.pipeline import make_pipeline, Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder
from sklearn.preprocessing import StandardScaler, KBinsDiscretizer, MinMaxScaler
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import PoissonRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_poisson_deviance

processor = ColumnTransformer(
    [
        ('categorical_oh',OneHotEncoder(drop='if_binary',sparse=False,handle_unknown='ignore'),#,max_categories=10)#,min_frequency=0.05),
         ['product','Region_POD','Equipo','Atmosfera','direct']),
        ('time_scaler',MinMaxScaler(),['POD_ETA']),
        ('pass_thru_numerical','passthrough',['Emb'])
    ],
    remainder="drop",
)

df_train, df_test = train_test_split(match_pd_big, test_size=0.3, random_state=98727)

poisson_pipe = Pipeline(
    [
        ('preprocessor',processor),
        ('regressor',PoissonRegressor(alpha=0.01))
    ]
).fit(df_train, df_train['clm_line_counter_All_rate'], regressor__sample_weight=df_train['Emb_line'])
gbt_pipe = Pipeline(
    [
        ('preprocessor',processor),
        ('regressor',HistGradientBoostingRegressor(learning_rate=0.0289,l2_regularization=0.07,max_bins=244,max_depth=35,max_iter=142,max_leaf_nodes=6,min_samples_leaf=20,loss='poisson'))        
    ]
).fit(df_train, df_train['clm_line_counter_All_rate'], regressor__sample_weight=df_train['Emb_line'])

# COMMAND ----------

y_pred_pois = poisson_pipe.predict(df_test)
y_pred_gbt = gbt_pipe.predict(df_test)

df_test['pred_pois'] = y_pred_pois
df_test['pred_gbt'] = y_pred_gbt

# COMMAND ----------

print(
    mean_absolute_error(df_test['clm_line_counter_All_rate'],df_test['pred_pois']),
    mean_squared_error(df_test['clm_line_counter_All_rate'],df_test['pred_pois']),
    mean_poisson_deviance(df_test['clm_line_counter_All_rate'],df_test['pred_pois']),
)

# COMMAND ----------

print(
    mean_absolute_error(df_test['clm_line_counter_All_rate'],df_test['pred_gbt'],sample_weight=df_test['Emb_line']),
    mean_squared_error(df_test['clm_line_counter_All_rate'],df_test['pred_gbt'],sample_weight=df_test['Emb_line']),
    mean_poisson_deviance(df_test['clm_line_counter_All_rate'],df_test['pred_gbt'],sample_weight=df_test['Emb_line']),
)

# COMMAND ----------

df_test[['clm_line_counter_All_rate','pred_pois','pred_gbt']].sum()

# COMMAND ----------

from sklearn.utils import gen_even_slices


def _mean_frequency_by_risk_group(y_true, y_pred, sample_weight=None, n_bins=100):
    """Compare predictions and observations for bins ordered by y_pred.

    We order the samples by ``y_pred`` and split it in bins.
    In each bin the observed mean is compared with the predicted mean.

    Parameters
    ----------
    y_true: array-like of shape (n_samples,)
        Ground truth (correct) target values.
    y_pred: array-like of shape (n_samples,)
        Estimated target values.
    sample_weight : array-like of shape (n_samples,)
        Sample weights.
    n_bins: int
        Number of bins to use.

    Returns
    -------
    bin_centers: ndarray of shape (n_bins,)
        bin centers
    y_true_bin: ndarray of shape (n_bins,)
        average y_pred for each bin
    y_pred_bin: ndarray of shape (n_bins,)
        average y_pred for each bin
    """
    idx_sort = np.argsort(y_pred)
    bin_centers = np.arange(0, 1, 1 / n_bins) + 0.5 / n_bins
    y_pred_bin = np.zeros(n_bins)
    y_true_bin = np.zeros(n_bins)

    for n, sl in enumerate(gen_even_slices(len(y_true), n_bins)):
        weights = sample_weight[idx_sort][sl]
        y_pred_bin[n] = np.average(y_pred[idx_sort][sl], weights=weights)
        y_true_bin[n] = np.average(y_true[idx_sort][sl], weights=weights)
    return bin_centers, y_true_bin, y_pred_bin


print(f"Actual number of claims: {df_test['clm_line_counter_All_rate'].sum()}")
fig, ax = plt.subplots(nrows=1, ncols=2, figsize=(12, 8))
plt.subplots_adjust(wspace=0.3)

for axi, model in zip(ax.ravel(), [poisson_pipe, gbt_pipe]):
    y_pred = model.predict(df_test)
    y_true = df_test["clm_line_counter_All_rate"].values
    exposure = df_test['Emb_line'].values#np.ones(len(y_true))#df_test["Exposure"].values
    q, y_true_seg, y_pred_seg = _mean_frequency_by_risk_group(
        y_true, y_pred, sample_weight=exposure, n_bins=10
    )

    # Name of the model after the estimator used in the last step of the
    # pipeline.
    print(f"Predicted number of claims by {model[-1]}: {np.sum(y_pred * exposure):.1f}")

    axi.plot(q, y_pred_seg, marker="x", linestyle="--", label="predictions")
    axi.plot(q, y_true_seg, marker="o", linestyle="--", label="observations")
    axi.set_xlim(0, 1.0)
    axi.set_ylim(0, 0.1)
    axi.set(
        title=model[-1],
        xlabel="Fraction of samples sorted by y_pred",
        ylabel="Mean Frequency (y_pred)",
    )
    axi.legend()
plt.tight_layout()

# COMMAND ----------

from sklearn.metrics import auc


def lorenz_curve(y_true, y_pred, exposure):
    y_true, y_pred = np.asarray(y_true), np.asarray(y_pred)
    exposure = np.asarray(exposure)

    # order samples by increasing predicted risk:
    ranking = np.argsort(y_pred)
    ranked_frequencies = y_true[ranking]
    ranked_exposure = exposure[ranking]
    cumulated_claims = np.cumsum(ranked_frequencies * ranked_exposure)
    cumulated_claims /= cumulated_claims[-1]
    cumulated_exposure = np.cumsum(ranked_exposure)
    cumulated_exposure /= cumulated_exposure[-1]
    return cumulated_exposure, cumulated_claims


fig, ax = plt.subplots(figsize=(8, 8))

for model in [poisson_pipe, gbt_pipe]:
    y_pred = model.predict(df_test)
    cum_exposure, cum_claims = lorenz_curve(
        df_test["clm_line_counter_All_rate"], y_pred, df_test['Emb_line'].astype(np.float64)#np.ones(len(y_pred))#df_test["Exposure"]
    )
    gini = 1 - 2 * auc(cum_exposure, cum_claims)
    label = "{} (Gini: {:.2f})".format(model[-1], gini)
    ax.plot(cum_exposure, cum_claims, linestyle="-", label=label)

# Oracle model: y_pred == y_test
cum_exposure, cum_claims = lorenz_curve(
    df_test["clm_line_counter_All_rate"], df_test["clm_line_counter_All_rate"], df_test['Emb_line'].astype(np.float64)#np.ones(len(df_test))#df_test["Exposure"]
)
gini = 1 - 2 * auc(cum_exposure, cum_claims)
label = "Oracle (Gini: {:.2f})".format(gini)
ax.plot(cum_exposure, cum_claims, linestyle="-.", color="gray", label=label)

# Random Baseline
ax.plot([0, 1], [0, 1], linestyle="--", color="black", label="Random baseline")
ax.set(
    title="Lorenz curves by model",
    xlabel="Cumulative proportion of exposure (from safest to riskiest)",
    ylabel="Cumulative proportion of claims",
)
ax.legend(loc="upper left")

# COMMAND ----------

# MAGIC %md ## feature correlations

# COMMAND ----------

transformed = processor.transform(match_pd_big)
feature_names = processor.get_feature_names_out()
df_proc = pd.DataFrame(transformed, columns=feature_names)
plt.figure(figsize=(18,20))
sns.heatmap(df_proc.corr())
plt.show()

# COMMAND ----------

product_feats = [x for x in feature_names if '__product_' in x]
region_feats = [x for x in feature_names if '__Region_POD_' in x]
equipo_feats = [x for x in feature_names if '__Equipo_' in x]
atmosphere_feats = [x for x in feature_names if '__Atmosfera_' in x]

# COMMAND ----------

corr_df = df_proc.corr()
plt.figure(figsize=(12,15))
sns.heatmap(corr_df.loc[product_feats,region_feats])
plt.show()

# COMMAND ----------

plt.figure(figsize=(12,15))
sns.heatmap(corr_df.loc[product_feats,equipo_feats])
plt.show()

# COMMAND ----------

plt.figure(figsize=(12,15))
sns.heatmap(corr_df.loc[product_feats,atmosphere_feats])
plt.show()

# COMMAND ----------

plt.figure(figsize=(12,15))
sns.heatmap(corr_df.loc[region_feats,equipo_feats])
plt.show()

# COMMAND ----------

plt.figure(figsize=(12,15))
sns.heatmap(corr_df.loc[atmosphere_feats,equipo_feats])
plt.show()

# COMMAND ----------

# MAGIC %md ## Credibility
# MAGIC why not the same mean?
# MAGIC calcualting different

# COMMAND ----------

print(
    (match_pd_big['clm_line_counter_All_rate'] * match_pd_big['Emb_line'].astype(float)).sum()/match_pd_big['Emb_line'].sum(),(match_pd['clm_line_counter_All'] / match_pd['Emb'].astype(float)).mean(),
    "\n",
    (match_pd_big['clm_line_counter_All_rate'] * match_pd_big['Emb_line'].astype(float)).mean(),(match_pd['clm_line_counter_All'] / match_pd['Emb'].astype(float)).mean(),
    "\n",
    (match_pd_big['clm_line_counter_All_rate']).mean(),(match_pd['clm_line_counter_All'] / match_pd['Emb'].astype(float)).mean(),
    "\n",
    (match_pd_big['clm_line_counter_All_rate'] / match_pd_big['Emb_line'].astype(float)).mean(),(match_pd['clm_line_counter_All'] / match_pd['Emb'].astype(float)).mean(),
    "\n",
    (match_pd_big['clm_line_counter_All_rate'] * match_pd_big['Emb_line'].astype(float)).mean(),(match_pd['clm_line_counter_All'].sum() /match_pd['Emb'].sum()),
    "\n",
    (match_pd_big['clm_line_counter_All_rate'] * match_pd_big['Emb_line'].astype(float)).sum()/match_pd_big['Emb_line'].sum(),(match_pd['clm_line_counter_All'].sum() /match_pd['Emb'].sum()),
)

# COMMAND ----------

def mean_of_product(product, data=match_pd) : 
    """
    calcualte mean of frequency for given product
    """
    fltr = (data['product']==product)
    mean = (data[fltr]['clm_line_counter_All_rate'] * data[fltr]['Emb_line']).sum()/data[fltr]['Emb_line'].sum()
    #previous (data[fltr]['clm_line_counter_All_rate'] * data[fltr]['Emb_line']).mean()
    return mean
def estimate_of_mean_resample(product, data, n=1000) : 
    """
    resample values of certain product and calculate mean to see distribution of mean
    """
    outs = np.zeros(n)
    data_new = data[data['product']==product]
    for i in range(n) : 
        data_resample = data_new.sample(len(data_new), replace=True)
        mean = mean_of_product(product, data_resample)
        outs[i] = mean
    return outs
for frt in ['apple','avocado','banana','blueberry','cherry','citrus','grape','kiwifruit','pineapple','plum'] :
    frt_mean = mean_of_product(frt,match_pd_big)
    frt_means = estimate_of_mean_resample(frt,match_pd_big)
    prob_within_10 = (np.abs(frt_means - frt_mean )<= 0.1 * frt_mean).sum() / 1000.
    print(f"{frt} probability within 10% of mean {round(frt_mean,3)} : {round(prob_within_10*100,1)}%")
