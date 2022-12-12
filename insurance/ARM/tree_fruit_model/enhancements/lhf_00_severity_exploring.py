# Databricks notebook source
# MAGIC %pip install scikit-learn==1.1.1

# COMMAND ----------

# MAGIC %run "../../arm_config"

# COMMAND ----------

# MAGIC %md
# MAGIC # Exploration Notebook
# MAGIC 
# MAGIC Not meant to be repeated

# COMMAND ----------

fields = ['ESTADO','CLIENTE','MONTO_RECLAMADO','MONTO_RECUPERADO','source','Causa_Probable_','Cajas_','Kilos_','Monto_Siniestro_','Monto_Recupero_Cliente_','Monto_Recupero_Operador_',
         'Costo_Inspeción_','Monto_Operador_','Monto_Aseguradora_','Costo_Judicial_','client_path','ACCIONES','POD','POL_clean','product','shipper_clean','operator_clean',
         'vessel_clean','client_member']
df_spark = sql('select * from prod_bronze.arm_claims_complete_cleaned').select(fields)
num_fields = [x[0] for x in df_spark.dtypes if x[1] == 'double']
num_fields.remove('Cajas_')
num_fields.remove('Kilos_')
filters = [col(x).isNotNull() for x in num_fields]
logical_or = lambda u, v : (u) | (v)
df_spark_2 = df_spark.filter(reduce(logical_or, filters))

# COMMAND ----------

import pyspark
[*map(pyspark.sql.DataFrame.count, [df_spark,df_spark_2])]

# COMMAND ----------

df = df_spark.toPandas()
dfalt = df.fillna(0)
df_ucc = df[df['client_member']!='Tercero']
dfalt_ucc = dfalt[dfalt['client_member']!='Tercero']
def pair_plots(x,y,data0=df,data1=dfalt):
    fig, ax = plt.subplots(nrows=1,ncols=2,figsize=(20,9),sharey=True)
    sns.regplot(data=data0,x=x,y=y,ax=ax[0])
    sns.regplot(data=data1,x=x,y=y,ax=ax[1])
    plt.show()

# COMMAND ----------

df

# COMMAND ----------

pair_plots('MONTO_RECLAMADO','Monto_Siniestro_')
pair_plots('MONTO_RECLAMADO','Monto_Siniestro_',df_ucc,dfalt_ucc)

# COMMAND ----------

pair_plots(x='MONTO_RECLAMADO',y='MONTO_RECUPERADO')
pair_plots('MONTO_RECLAMADO','MONTO_RECUPERADO',df_ucc,dfalt_ucc)

# COMMAND ----------

pair_plots('MONTO_RECLAMADO','Monto_Operador_')
pair_plots('MONTO_RECLAMADO','Monto_Operador_',df_ucc,dfalt_ucc)

# COMMAND ----------

df[num_fields].isna().sum() / len(df)

# COMMAND ----------

df[df['MONTO_RECLAMADO'].isna()]['ESTADO'].value_counts(),df[~df['MONTO_RECLAMADO'].isna()]['ESTADO'].value_counts()

# COMMAND ----------

df[(~df['MONTO_RECLAMADO'].isna())&(df['ESTADO']=='Finalizado')]

# COMMAND ----------

fig, ax = plt.subplots(nrows=1,ncols=2,figsize=(20,9))
sns.regplot(data=df[df['Costo_Inspeción_']<999999],x='MONTO_RECLAMADO',y='Costo_Inspeción_',ax=ax[0])
sns.regplot(data=dfalt[dfalt['Costo_Inspeción_']<999999],x='MONTO_RECLAMADO',y='Costo_Inspeción_',ax=ax[1])
plt.show()

# COMMAND ----------

top = [num_fields[x] for x in np.argmax(dfalt[num_fields].values,axis=1)]
values = [*set(top)]
n = len(top)
{v:top.count(v)/n for v in values},n

# COMMAND ----------

from io import StringIO
import nltk
nltk.download('wordnet')
nltk.download('omw-1.4')
from nltk.stem import WordNetLemmatizer
lemmat = WordNetLemmatizer()
import re
fn_container_value = "average_commodity_container_value.rtf"
with open(os.path.join(tables_dir,fn_container_value), 'rb') as file : 
    text = bytes.decode(file.read())
clean_list = [re.sub('[\$,]','',re.sub('\.',',',re.sub(r"\\f0|\\fs24|\\cf0|\\|\s|}|$|50120",'',x))).lower()
              for x in text.split('\n')[7::2]]
data = pd.DataFrame(
    [(clean_list[i], clean_list[i+1], clean_list[i+2]) 
     for i in range(3,len(clean_list),3)]
)
data.columns = [re.sub("m'e1ximo","maximum",x).lower() for x in clean_list[:3]]
data['product'] = data['product'].apply(lemmat.lemmatize)
data[['average','maximum']] = data[['average','maximum']].apply(pd.to_numeric, axis=1)
data['ratio'] = data['average'] / data['maximum']
data

# COMMAND ----------

from datetime import datetime
shipment_size_spark = spark.createDataFrame(data).withColumn('time_period',lit('2021-FH2022')).withColumn('__ingested_at',lit(datetime.now()))
(
    shipment_size_spark
    .write
    .format('delta')
    .mode('overwrite')
    .saveAsTable('prod_bronze.arm_chile_peru_lhf_shipment_size')
)

# COMMAND ----------

avg_loss = dfalt.groupby('product').agg(dict(**{x:np.mean for x in num_fields},**{'ESTADO':'count'}))
loss_compare = avg_loss.merge(data,left_index=True,right_on='product')
loss_compare[['product','ESTADO','average','MONTO_RECLAMADO','MONTO_RECUPERADO','Monto_Siniestro_']]

# COMMAND ----------

avg_loss = df.groupby('product').agg(dict(**{x:np.mean for x in num_fields},**{'ESTADO':'count'}))
loss_compare = avg_loss.merge(data,left_index=True,right_on='product')
loss_compare[['product','ESTADO','average','MONTO_RECLAMADO','MONTO_RECUPERADO','Monto_Siniestro_']]

# COMMAND ----------

df['client_member']

# COMMAND ----------

# MAGIC %md 
# MAGIC # Get a dataset

# COMMAND ----------

default_fields = fields
def get_a_dataset(fields:list, start_df, member, *filters) : 
    """
    fields - list of fields that you want
    start_df in [df, dfalt] (dfalt has filled na values with 0)
    member ucc or all (None)
    filters - list of filters you want to apply to dataset (like status, field is not null, etc.)
    """
    assert member in ['ucc','all','tercero'] or member is None, 'invalid member'
    if member == 'ucc' : 
        member_filter = (start_df['client_member'] != 'Tercero')
    elif member == 'all' or member is None : 
        member_filter = (np.zeros_like(start_df['client_member'])==0)
    elif member == 'tercero' : 
        member_filter = (start_df['client_member'] == 'Tercero')
    else : 
        raise ValueError('???')
    logical_and = lambda u, v : (u) & (v)
    if len(filters) > 0 : 
        other_filters = reduce(logical_and, filters)
    else : 
        other_filters = (np.zeros_like(start_df['client_member'])==0)
    df = start_df.copy()[(member_filter) & (other_filters)][fields]
    return df
    
get_a_dataset(default_fields, df, 'all',)

# COMMAND ----------

# MAGIC %md # explore ucc dataset

# COMMAND ----------

dbutils.widgets.dropdown("member","ucc",["ucc","tercero","all"])
dbutils.widgets.dropdown("product_limit","y",["y","n"])
membership = dbutils.widgets.get("member")
limit_products = dbutils.widgets.get("product_limit")=="y"
if limit_products : 
    dataset = get_a_dataset(default_fields, dfalt, membership,dfalt['product'].isin(loss_compare['product']))
else : 
    dataset = get_a_dataset(default_fields, dfalt, membership)
dataset

# COMMAND ----------

def nonzero_percent(series) : 
    n = len(series) 
    zeros = np.sum(series!=0)
    return float(zeros) / float(n)
dataset.groupby('ESTADO')[['MONTO_RECLAMADO','MONTO_RECUPERADO','Monto_Siniestro_','Monto_Recupero_Cliente_','Monto_Recupero_Operador_']].agg(nonzero_percent)

# COMMAND ----------

dataset.groupby('product')[['MONTO_RECLAMADO','MONTO_RECUPERADO','Monto_Siniestro_','Monto_Recupero_Cliente_','Monto_Recupero_Operador_']].agg([nonzero_percent,np.mean])

# COMMAND ----------

dataset.groupby(['ESTADO','product'])[['MONTO_RECLAMADO','MONTO_RECUPERADO','Monto_Siniestro_','Monto_Recupero_Cliente_','Monto_Recupero_Operador_']].agg([nonzero_percent,np.mean])

# COMMAND ----------

groupd=dataset.groupby(['product','ESTADO'])[['MONTO_RECLAMADO','MONTO_RECUPERADO','Monto_Siniestro_','Monto_Recupero_Cliente_','Monto_Recupero_Operador_']].agg([nonzero_percent,np.mean])

# COMMAND ----------

avg_lookup = data[['product','average']].set_index('product').to_dict()['average']
def plot_dists(df, product, statuses) : 
    if product in avg_lookup : 
        vline = avg_lookup[product]
    n_plots = len(statuses)
    fig, ax = plt.subplots(ncols=1, nrows=n_plots, figsize=(10, 10+8*(n_plots-1)), sharex=True, )
    plot_df = df[df['product']==product]\
    [['product','ESTADO','MONTO_RECLAMADO','MONTO_RECUPERADO','Monto_Siniestro_','Monto_Recupero_Cliente_','Monto_Recupero_Operador_']]\
    .melt(id_vars=['product','ESTADO'])
    for i, s in enumerate(statuses) : 
        subplot_df = plot_df[plot_df['ESTADO']==s]
        sns.kdeplot(data=subplot_df, x='value', hue='variable', ax=ax[i],bw_adjust=0.5)
        ax[i].tick_params(labelbottom=True)
        ax[i].set_title(s)
        if product in avg_lookup : 
            ax[i].vlines(vline,0,ax[i].get_ylim()[1])
    plt.suptitle(product)
    plt.show()
groupd.loc[groupd.index.levels[0][0]].index
plot_dists(dataset, 'blueberry',['Recupero','Siniestro','Judicial','Finalizado','Pagado'])

# COMMAND ----------

plot_dists(dataset, 'cherry',['Recupero','Siniestro','Judicial','Finalizado','Pagado'])

# COMMAND ----------

plot_dists(dataset, 'apple',['Recupero','Siniestro','Judicial','Finalizado','Pagado'])

# COMMAND ----------

all_piv = (
    pd.pivot_table(dataset,
                   index='product',
                   columns='ESTADO',
                   values='CLIENTE',
                   aggfunc=lambda x : len(x),
                   fill_value=0
                  ).reset_index()
)
all_status = ['Finalizado','Judicial','Pagado','Recupero','Siniestro']
all_but_sin_status = ['Finalizado','Judicial','Pagado','Recupero']
all_but_sinjud_status = ['Finalizado','Pagado','Recupero']
all_piv['total_n_losses'] = all_piv[all_status].sum(axis=1)
all_piv['total_n_losses_not_siniestro'] = all_piv[all_but_sin_status].sum(axis=1)
all_piv['total_n_losses_not_siniestrojudicial'] = all_piv[all_but_sinjud_status].sum(axis=1)
all_piv
for s in all_status : 
    new_status = f'pct_all_{s.lower()}'
    all_piv[new_status] = all_piv[s] / all_piv['total_n_losses']

for s in all_but_sin_status : 
    new_status = f'pct_not_siniestro_{s.lower()}'
    all_piv[new_status] = all_piv[s] / all_piv['total_n_losses_not_siniestro']

for s in all_but_sinjud_status : 
    new_status = f'pct_not_siniestrojudicial_{s.lower()}'
    all_piv[new_status] = all_piv[s] / all_piv['total_n_losses_not_siniestrojudicial']  
all_piv

# COMMAND ----------

#'dbfs/tables/prod_bronze/parsyl/prod_bronze/arm/web_portal'
#dbutils.fs.ls('/tables/')
#dbutils.fs.ls(os.path.join('/tables/prod_bronze/parsyl/prod_bronze/arm/web_portal','client_100','siniestro_1199','AoR.docx'))
#with open(os.path.join('/dbfs/tables/prod_bronze/parsyl/prod_bronze/arm/web_portal','client_100','siniestro_1199','AoR.docx'), 'rb') as file : 
#    x=file.read()
#x

# COMMAND ----------

dataset[dataset['ESTADO'].isin(['Pagado','Recupero'])].groupby(['product'])[num_fields].mean()

# COMMAND ----------

data = data.replace({'50120coconuts':'coconut','orange':'citrus','nectarine':'stone fruit'})
data

# COMMAND ----------

# MAGIC %md 
# MAGIC # Methods for pricing severity
# MAGIC 
# MAGIC - option 1 : tweedie regressor (is paid, if so how much?) 
# MAGIC   - this probably underestimates
# MAGIC - option 2 : Gamma regressor on paid
# MAGIC   - this probably overestimates
# MAGIC   
# MAGIC using these only b.c. the math is easy not necessarily because goodness of fit. but it is reasonable to use gamma
# MAGIC 
# MAGIC alternatively could use emperical dist, but not a lot of data to assume it should be like that in future
# MAGIC 
# MAGIC neglected - TREND

# COMMAND ----------

# MAGIC %md
# MAGIC # Potential pricing scheme - Tweedie
# MAGIC 
# MAGIC  - known fruit, get probability of paid and average value
# MAGIC    - average loss may be different (lower) than average value
# MAGIC  - average claims is loss rate * (p(paid | fruit) * average loss + p(not paid | fruit) * 0) + (1- loss rate) * 0 (or just use gamma regressor)
# MAGIC  - for deductible & limit dynamics, assume loss distribution is gamma with constant coefficient of variation
# MAGIC    - use nasty loss model formulas to calculate insurance paid portion
# MAGIC  - for those that do not have statisitical significance, blend toward middle
# MAGIC  - test if you can do a regressor (dummy regressor) or fit a compound model & if it any different or better
# MAGIC  
# MAGIC  
# MAGIC  for LHF, need these: 
# MAGIC  ```'grape'✅,'pineapple'✅,'apple'✅,'blueberry'✅,'cherry'✅,'citrus'(sorta),'walnut'❌,'avocado'❌,'pear'✅,'kiwifruit'✅,'stone fruit'(sorta),'plum'✅,'mango'❌```
# MAGIC  

# COMMAND ----------

lhf_fruits = ['grape','pineapple','apple','blueberry','cherry','citrus','walnut','avocado','pear','kiwifruit','stone fruit','plum','mango']
dataset['product'].replace(
    {
        'nectarine':'stone fruit',
        'tangerine':'citrus',
        'plum, see peaches and nectarines':'plum',
        'peach, plum and nectarine production':'stone fruit',
        'peach':'stone fruit'
    },
    inplace=True
)
dataset['product'].value_counts()

# COMMAND ----------

mod_dataset = dataset[dataset['product'].isin(lhf_fruits)].merge(data[['product','average']], left_on='product',right_on='product',how='left')

# COMMAND ----------

def make_analytics_dataset(df) : 
    out_df = df[df['ESTADO'].isin(['Pagado','Recupero','Finalizado'])].copy()
    out_df['loss_amount'] = np.where(
        out_df['ESTADO']=='Finalizado',
        0,
        out_df['MONTO_RECLAMADO']
    )
    out_df['amount_to_client'] = np.where(
        out_df['ESTADO']=='Finalizado',
        0,
        out_df['Monto_Recupero_Cliente_']
    )
    out_df['amount_operator'] = np.where(
        out_df['ESTADO']=='Finalizado',
        0,
        out_df['Monto_Recupero_Operador_']
    )
    out_df['is_paid'] = np.where(
        out_df['ESTADO']=='Finalizado',
        0,
        1
    )
    return out_df[['product','is_paid','loss_amount','amount_to_client','amount_operator']]
df_basic = make_analytics_dataset(mod_dataset)

# COMMAND ----------

# MAGIC %md 
# MAGIC 
# MAGIC figure out what p should be.
# MAGIC  
# MAGIC it should be more than 1.5 because the CV > 1 (most often) but less than 2
# MAGIC 
# MAGIC how to calculate p? hyperparameter optimization? resampling MCM?
# MAGIC 
# MAGIC also need to extract gamma coefficients to apply deductible - how to do in this model"??>>>

# COMMAND ----------

from functools import partial
from itertools import product
from sklearn.model_selection import train_test_split
from sklearn.linear_model import GammaRegressor, TweedieRegressor, LinearRegression, PoissonRegressor
from sklearn.metrics import mean_gamma_deviance, mean_squared_error, mean_tweedie_deviance
from sklearn.preprocessing import OneHotEncoder
from sklearn.model_selection import RepeatedKFold
import mlflow
from hyperopt import fmin, hp, tpe, pyll
from hyperopt import SparkTrials, STATUS_OK, Trials

df_train, df_test = train_test_split(df_basic, test_size=0.25, random_state=77874484)

oh = OneHotEncoder(sparse=False, min_frequency=5)
product_cat_train = oh.fit_transform(df_train[['product',]])
product_cat_test = oh.transform(df_test[['product',]])
y_train = df_train['loss_amount'].values
y_test = df_test['loss_amount'].values

def kfold_score(model, n_repeats=5, n_splits=8, loss=mean_squared_error,df_train=None, y_train=None, sample_weight=None) : 
    scores = []
    kfold = RepeatedKFold(n_repeats=n_repeats, n_splits=n_splits)
    for train_id, val_id in kfold.split(df_train,y_train) :
        x_t, y_t = df_train[train_id], y_train[train_id]
        x_v, y_v = df_train[val_id], y_train[val_id]
        if sample_weight is not None : 
            train_weight, val_weight = sample_weight.iloc[train_id], sample_weight.iloc[val_id]
            model.fit(x_t, y_t, sample_weight=train_weight)
            y_pred = np.clip(model.predict(x_v),1e-12,1e12)
            score = loss(y_v, y_pred, sample_weight=val_weight)
        else : 
            model.fit(x_t, y_t, sample_weight=None)
            y_pred = np.clip(model.predict(x_v),1e-12,1e12)
            score = loss(y_v, y_pred,)            
        scores.append(score)
    return np.mean(scores)

def train_model(model,params, df_train, y_train, **kwargs) : 
    modelToUse = model(**params)
    loss = kfold_score(model=modelToUse, df_train=df_train,y_train=y_train, **kwargs)
    return loss




tweedie = TweedieRegressor(power=1.5, alpha=0.1, max_iter=10000)
tweedie.fit(product_cat_train, df_train['loss_amount'])
preds = tweedie.predict(product_cat_test)
tpows = [1.4,1.5,1.6,1.7,1.8,1.85,1.9,1.95]
[mean_tweedie_deviance(df_test['loss_amount'],preds,power=x) for x in tpows]

test_params = {'power':1.6,'alpha':0.1,}
train_model(TweedieRegressor, test_params, product_cat_train, y_train, **{'loss':partial(mean_tweedie_deviance, power=1.8)})

# COMMAND ----------

# same power, not ideal
search_space_tweedie = {
    'power': hp.uniform('power',1.4,1.999),
    'alpha':hp.loguniform('alpha',-6,6),
}

def train_model_tweedie(params) : 
    """same power (might force it up to get better score)"""
    power = params['power']
    return train_model(model=TweedieRegressor,
                      params=params,
                      df_train=product_cat_train,
                      y_train=y_train,
                      **{'loss':partial(mean_tweedie_deviance, power=power)})

best_params = fmin(fn=train_model_tweedie,
                  space=search_space_tweedie,
                  algo=tpe.suggest,
                  max_evals=64,
                  trials=SparkTrials(parallelism=4)
                  )
best_params

# COMMAND ----------

#random power for both, not ideal
search_space_tweedie = {
    'power': hp.uniform('power',1.4,1.999),
    'alpha':hp.loguniform('alpha',-6,6),
    'eval_power' : hp.uniform('eval_power', 1.4, 1.999)
}

def train_model_tweedie(params) : 
    """random power (uses high eval p and low model p)"""
    power = params['eval_power']
    params.pop('eval_power')
    return train_model(model=TweedieRegressor,
                      params=params,
                      df_train=product_cat_train,
                      y_train=y_train,
                      **{'loss':partial(mean_tweedie_deviance, power=power)})

best_params = fmin(fn=train_model_tweedie,
                  space=search_space_tweedie,
                  algo=tpe.suggest,
                  max_evals=64,
                  trials=SparkTrials(parallelism=4)
                  )
best_params

# COMMAND ----------

#eval all, overly complicated grid search :) https://github.com/hyperopt/hyperopt/issues/200
eval_p_space = np.arange(1.5,1.99,0.06)
eval_a_space = np.arange(0,0.5,0.1)
"""
def objective(args):
    #print(args)
    return 0
from hyperopt.base import miscs_update_idxs_vals
from hyperopt.pyll.base import dfs, as_apply
from hyperopt.pyll.stochastic import implicit_stochastic_symbols


class ExhaustiveSearchError(Exception):
    pass


def validate_space_exhaustive_search(space):
    supported_stochastic_symbols = ['randint', 'quniform', 'qloguniform', 'qnormal', 'qlognormal', 'categorical']
    for node in dfs(as_apply(space)):
        if node.name in implicit_stochastic_symbols:
            if node.name not in supported_stochastic_symbols:
                raise ExhaustiveSearchError('Exhaustive search is only possible with the following stochastic symbols: ' + ', '.join(supported_stochastic_symbols))


def suggest(new_ids, domain, trials, seed, nbMaxSucessiveFailures=1000):

    # Build a hash set for previous trials
    hashset = set([hash(frozenset([(key, value[0]) if len(value) > 0 else ((key, None))
                                   for key, value in trial['misc']['vals'].items()])) for trial in trials.trials])

    rng = np.random.RandomState(seed)
    rval = []
    for _, new_id in enumerate(new_ids):
        newSample = False
        nbSucessiveFailures = 0
        while not newSample:
            # -- sample new specs, idxs, vals
            idxs, vals = pyll.rec_eval(
                domain.s_idxs_vals,
                memo={
                    domain.s_new_ids: [new_id],
                    domain.s_rng: rng,
                })
            new_result = domain.new_result()
            new_misc = dict(tid=new_id, cmd=domain.cmd, workdir=domain.workdir)
            miscs_update_idxs_vals([new_misc], idxs, vals)

            # Compare with previous hashes
            h = hash(frozenset([(key, value[0]) if len(value) > 0 else (
                (key, None)) for key, value in vals.items()]))
            if h not in hashset:
                newSample = True
            else:
                # Duplicated sample, ignore
                nbSucessiveFailures += 1
            
            if nbSucessiveFailures > nbMaxSucessiveFailures:
                # No more samples to produce
                return []

        rval.extend(trials.new_trial_docs([new_id],
                                          [None], [new_result], [new_misc]))
    return rval

search_space_tweedie = {
    'power': hp.quniform('power',1.4,1.999,0.025),
    'alpha':hp.qloguniform('alpha',-6,1,0.20000),
}
search_space_tweedie = {
    'power': hp.quniform('power',1.4,1.999,0.05),
    'alpha':hp.qloguniform('alpha',-6,0,1.0),
}
validate_space_exhaustive_search(search_space_tweedie)
trials = Trials()
best = fmin(fn=objective,
            space=search_space_tweedie,
            trials=trials,
            algo=partial(suggest, nbMaxSucessiveFailures=1000),
            max_evals=1000,
            show_progressbar=False)

trial_vals = trials.vals


def train_model_tweedie_group(params) : 
    "iterate over p"
    
    loss_ps = {
        p : train_model(model=TweedieRegressor,
                         params=params,
                         df_train=product_cat_train,
                         y_train=y_train,
                         **{'loss':partial(mean_tweedie_deviance, power=p)})
        
        for p in eval_p_space
    }
    return loss_ps
out_dict = {}
for a, p in zip(trial_vals['alpha'], trial_vals['power']) :
    out_dict[(a,p)] = train_model_tweedie_group({'alpha':a,'power':p})
out_dict"""

def train_model_tweedie_group(params) : 
    '''"iterate over p"'''
    alpha = params['alpha']
    power = params['power']
    loss_ps = [
        (
            p ,
            train_model(model=TweedieRegressor,
                         params=params,
                         df_train=product_cat_train,
                         y_train=y_train,
                         **{'loss':partial(mean_tweedie_deviance, power=p)})
        )
        for p in eval_p_space
    ]
    df = pd.DataFrame(loss_ps, columns=['eval_p','tweedie_deviance'])
    df['alpha'] = alpha
    df['model_p'] = power
    return df
def grid_search() : 
    """
    loop through all alpha & power & log score with each eval_p
    """
    dfs = [train_model_tweedie_group({'alpha':a,'power':p}) 
          for a,p in product(eval_a_space,eval_p_space)]
    outdf = pd.concat(dfs, axis=0)
    return outdf

gs_results = grid_search() # takes about 10 minutes

# COMMAND ----------

gs_results

# COMMAND ----------

# goal - plot x -> eval p, y -> loss with curves representing param set
# looks like it doesn't matter 😞
matplotlib.rcParams['axes.prop_cycle'] = matplotlib.cycler(color=['c', 'b', 'm', 'r', 'y', 'g', 'k']) 
def plot_loss_curves(data) : 
    chunks = [*data.groupby(['alpha','model_p']).count().index]
    fig, ax = plt.subplots(figsize=(16,13))
    for x in chunks : 
        subdata = data[(data['alpha']==x[0]) & (data['model_p']==x[1])]
        ax.plot(subdata['eval_p'],subdata['tweedie_deviance'])
        ax.set_yscale('log')
    plt.legend([f"alpha={x[0]}, power={round(x[1],3)}" for x in chunks])
    plt.show()

nonzero_alpha = gs_results[gs_results['alpha']>0.0]
plot_loss_curves(nonzero_alpha)

# COMMAND ----------

best=nonzero_alpha[nonzero_alpha['tweedie_deviance']<nonzero_alpha['tweedie_deviance'].min()+3e-2].sort_values('tweedie_deviance')
best

# COMMAND ----------

best_params = best.iloc[0].to_dict()
best_params.pop('tweedie_deviance')
best_params

# COMMAND ----------

oh.categories_[0]

# COMMAND ----------

with mlflow.start_run() :
    
    tweedie = TweedieRegressor(power=best_params['model_p'],alpha=best_params['alpha'])
    tweedie.fit(product_cat_train, y_train)
    y_pred = np.clip(tweedie.predict(product_cat_test),1e-12,1e12)
    mean_td_same_p = mean_tweedie_deviance(y_test, y_pred,power=best_params['model_p'])
    mean_td_opt_p = mean_tweedie_deviance(y_test, y_pred,power=best_params['eval_p'])
    mean_sqe = mean_squared_error(y_test,y_pred)
    coefs = dict(zip(oh.categories_[0],tweedie.coef_))
    bias = {'bias':tweedie.intercept_}
    params = best_params
    params['name'] = str(tweedie)
    scores = {'mean_tweedie_dev_same_p':mean_td_same_p,
             'mean_td_optimized_p':mean_td_opt_p,
             'mse':mean_sqe}
    mlflow.log_metrics(scores)
    mlflow.log_params(params)
    mlflow.log_dict(coefs,'coefficients')
    mlflow.log_dict(bias,'bias')
    mlflow.sklearn.log_model(tweedie,'tweedie regressor')

# COMMAND ----------

coefs, bias

# COMMAND ----------

for i,k in enumerate(coefs.keys()) : 
    row = oh.transform(pd.DataFrame([k]))
    pred = tweedie.predict(row)
    print(f"prediction for {k} : \n\t{pred}\n")
#row = oh.transform(pd.DataFrame(['garlic']))
pred = tweedie.predict(np.array([np.zeros(12)]))
print(f"prediction for other : \n\t{pred}\n")

# COMMAND ----------

out = []
for i,k in enumerate(coefs.keys()) : 
    row = oh.transform(pd.DataFrame([k]))
    pred = tweedie.predict(row)
    out.append((k,pred[0]))
pred = tweedie.predict(np.array([np.zeros(12)]))
out.append(('other',pred[0]))
pred_df = pd.DataFrame(out, columns=['product','expected_loss_given_loss'])
pred_df.to_parquet(os.path.join(asset_path,'commodity_expected_loss_amount_given_loss'))
with open(os.path.join(asset_path,'commodity_loss_given_loss_model_coef.pkl'), 'wb') as file : 
    pickle.dump(coefs,file, protocol=pickle.HIGHEST_PROTOCOL)
with open(os.path.join(asset_path,'commodity_loss_given_loss_model_bias.pkl'),'wb') as file : 
    pickle.dump(bias,file, protocol=pickle.HIGHEST_PROTOCOL)

# COMMAND ----------

# MAGIC %md 
# MAGIC # Next
# MAGIC 
# MAGIC Figure out how to modify expected claims from loss distribution given tweedie coefficients (need gamma coefficients) (or just simulate it)
# MAGIC 
# MAGIC do with gamma from ground-up

# COMMAND ----------

# MAGIC %md # Gamma
# MAGIC 
# MAGIC for this one I'm just going to take the losses with a claimed amount and fit a gamma and see if it works good 🤷‍♂️
# MAGIC 
# MAGIC it might not but it will be simpler & a better reflection of reality (unpaid losses depend on plan design)
# MAGIC 
# MAGIC just take claims with nonzero amount

# COMMAND ----------

mod_dataset[mod_dataset['product']=='grape']['MONTO_RECLAMADO'].hist(bins=50)

# COMMAND ----------

((mod_dataset['product']=='grape')&(mod_dataset['MONTO_RECLAMADO']==0)).sum()/((mod_dataset['product']=='grape').sum())

# COMMAND ----------

(mod_dataset['MONTO_RECLAMADO']==0).sum()/(len(mod_dataset))

# COMMAND ----------

def make_gamma_dataset(df) : 
    out_df = df[(df['ESTADO'].isin(['Pagado','Recupero','Finalizado']))&(df['MONTO_RECLAMADO']>0.)].copy()
    out_df['loss_amount'] = out_df['MONTO_RECLAMADO']
    out_df['amount_to_client'] = out_df['Monto_Recupero_Cliente_']
    out_df['amount_operator'] = out_df['Monto_Recupero_Operador_']
    out_df['is_paid'] = np.where(
        out_df['ESTADO']=='Finalizado',
        0,
        1
    )
    return out_df[['product','is_paid','loss_amount','amount_to_client','amount_operator']]
df_basic_g = make_gamma_dataset(mod_dataset)
df_basic_g

# COMMAND ----------

# MAGIC %md # START A NEW NOTEBOOK MY DUDE

# COMMAND ----------

df_train, df_test = train_test_split(df_basic_g, test_size=0.25, random_state=4787284)
import statsmodels.api as sm
oh = OneHotEncoder(sparse=False, min_frequency=5)
product_cat_train = oh.fit_transform(df_train[['product',]])
product_cat_test = oh.transform(df_test[['product',]])
y_train = df_train['loss_amount'].values
y_test = df_test['loss_amount'].values

gammaglm = sm.GLM(y_train, product_cat_train, family=sm.families.Gamma()).fit()
print(gammaglm.scale) # make sure predictions are the same too
gamma = GammaRegressor() 
gamma.fit(product_cat_train,y_train)
preds = gamma.predict(product_cat_test)
mean_gamma_deviance(y_test, preds)

# COMMAND ----------

gamma.coef_, gamma.intercept_

# COMMAND ----------


with mlflow.start_run() :
    
    gamma = GammaRegressor(max_iter=1000)
    gamma.fit(product_cat_train, y_train)
    y_pred = np.clip(gamma.predict(product_cat_test),1e-12,1e12)
    params = {'alpha':gamma.alpha,'max_iter':gamma.max_iter}
    mean_gd = mean_gamma_deviance(y_test, y_pred)
    mean_sqe = mean_squared_error(y_test,y_pred)
    coefs = dict(zip(oh.categories_[0],gamma.coef_))
    bias = {'bias':gamma.intercept_}
    scores = {'mean_gamma_deviance':mean_gd,
             'mse':mean_sqe}
    mlflow.log_metrics(scores)
    mlflow.log_params(params)
    mlflow.log_dict(coefs,'coefficients')
    mlflow.log_dict(bias,'bias')
    mlflow.sklearn.log_model(gamma,'gamma regressor')

# COMMAND ----------

for i,k in enumerate(coefs.keys()) : 
    row = oh.transform(pd.DataFrame([k]))
    pred = gamma.predict(row)
    print(f"prediction for {k} : \n\t{pred}\n")
#row = oh.transform(pd.DataFrame(['garlic']))
pred = gamma.predict(np.array([np.zeros(12)]))
print(f"prediction for other : \n\t{pred}\n")

# COMMAND ----------

out = []
for i,k in enumerate(coefs.keys()) : 
    row = oh.transform(pd.DataFrame([k]))
    pred = gamma.predict(row)
    out.append((k,pred[0]))
pred = gamma.predict(np.array([np.zeros(12)]))
out.append(('other',pred[0]))
pred_df = pd.DataFrame(out, columns=['product','expected_loss_gamma'])
pred_df.to_parquet(os.path.join(asset_path,'commodity_expected_loss_gamma'))
with open(os.path.join(asset_path,'commodity_loss_given_gamma.pkl'), 'wb') as file : 
    pickle.dump(coefs,file, protocol=pickle.HIGHEST_PROTOCOL)
with open(os.path.join(asset_path,'commodity_loss_gamma_model_bias.pkl'),'wb') as file : 
    pickle.dump(bias,file, protocol=pickle.HIGHEST_PROTOCOL)

# COMMAND ----------

# MAGIC %md #Gamma Deductible/Minimum translation
# MAGIC 
# MAGIC for Gamma distribution 
# MAGIC \\(X \\sim \\Gamma(\\alpha,\\theta)\\)
# MAGIC 
# MAGIC 
# MAGIC \\( E[X^k] =  \\frac{\\theta ^k \\Gamma(\\alpha + k)}{\\Gamma(\\alpha)} = \\theta ^ k (\\alpha + k - 1)...\\alpha , \\text{ if k is integer} \\)
# MAGIC 
# MAGIC 
# MAGIC and 
# MAGIC 
# MAGIC \\(E[\(X \wedge d\)^k]  = \\frac{\\theta ^k \\Gamma(\\alpha + k)}{\\Gamma(\\alpha)} \\Gamma(\\alpha + k ; x / \\theta) + x^k [1 - \\Gamma(\\alpha ; x/\\theta)]  =\\alpha(\\alpha+1)...(\\alpha+k-1)\\theta^k  \\Gamma(\\alpha + k ; x / \\theta) + x^k [1 - \\Gamma(\\alpha ; x/\\theta)] \\text{ if k is integer} \\) 
# MAGIC 
# MAGIC \\(E[X ; ded, lim] = E[X \wedge ded] - E[X \wedge lim]\\) or something like that
# MAGIC 
# MAGIC 
# MAGIC 
# MAGIC How do you take the E[Gamma] & find coefficients \\(\\alpha, \\theta\\)? MME? MLE? 
# MAGIC 
# MAGIC 
# MAGIC Can do for tweedie ,find \\( \\alpha \\text{ \\& } \\theta \\) https://en.wikipedia.org/wiki/Compound_Poisson_distribution#Compound_Poisson_Gamma_distribution
# MAGIC 
# MAGIC 
# MAGIC fill in unpaid, how much plan vs severity?
# MAGIC 
# MAGIC read on low deductible in p&c
# MAGIC 
# MAGIC 
# MAGIC ^ rate, not container level - can that be done? loss per value

# COMMAND ----------

# MAGIC %md
# MAGIC 
# MAGIC # What to do next
# MAGIC 
# MAGIC Given frequency from LHF, use severity from gamma model & make predictions based on this: 
# MAGIC   - total loss = frequency * severity
# MAGIC   - inputs commodity, destination, container deductible, container limit ; output technical rate per container
# MAGIC   - create table with space of predictions, UW can access them in looker dashboard by using required filters
# MAGIC   
# MAGIC   
# MAGIC Fill in unpaid 
# MAGIC   - all 0, all $5,000, randon number in between that fits dist.
# MAGIC   - see how this affects pricing
# MAGIC Spot check some claims to see if unpaid reason is mostly due to low cost
# MAGIC 
# MAGIC Can you make a per exposure rate? (assume container exposure is roughly same)
# MAGIC 
# MAGIC Get \\(\\alpha,\\theta\\) from expected value - is CV just <a href="https://dept.stat.lsa.umich.edu/~kshedden/Courses/Stat504/posts/glm/">\\(\\sqrt\\phi\\) </a> so need to find scale parameter

# COMMAND ----------

### compare predictions
tweedie = pd.read_parquet(os.path.join(asset_path,'commodity_expected_loss_amount_given_loss'))
gamma = pd.read_parquet(os.path.join(asset_path,'commodity_expected_loss_gamma'))

both = tweedie.merge(gamma, left_on='product',right_on='product')

fig, ax = plt.subplots(nrows=1, ncols=2, figsize=(25,10))
middle_tweedie = both[both['product']=='other']['expected_loss_given_loss'].values[0]
middle_gamma = both[both['product']=='other']['expected_loss_gamma'].values[0]

st, sg = both[both['product']!='other']['expected_loss_given_loss'],both[both['product']!='other']['expected_loss_gamma'] 
labt, labg = both[both['product']!='other']['product'], both[both['product']!='other']['product']
ax[0].bar(range(len(labt)),st)
#ax[0].set_xticks([*range(len(labt))], labels=labt)
ax[0].hlines(middle_tweedie,0,len(labt))

ax[1].bar(range(len(labg)),sg)
#ax[0].set_xticks([*range(len(labt))], labels=labt)
ax[1].hlines(middle_gamma,0,len(labg))

plt.show()

# COMMAND ----------

both['pct_diff_tweedie_bias'] = both['expected_loss_given_loss'] / middle_tweedie - 1
both['pct_diff_gamma_bias'] = both['expected_loss_gamma'] / middle_gamma - 1
both

# COMMAND ----------

sns.regplot(both['pct_diff_tweedie_bias'],both['pct_diff_gamma_bias'])

# COMMAND ----------


