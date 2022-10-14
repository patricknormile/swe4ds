# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

# MAGIC %md 
# MAGIC # Refined model
# MAGIC 
# MAGIC Update model based on feedback
# MAGIC  - use silver table for model ✅
# MAGIC    - store predictions ✅
# MAGIC  - credibility blend
# MAGIC  - severity ❌
# MAGIC  - global model

# COMMAND ----------

from datetime import datetime
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_tweedie_deviance
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error,mean_poisson_deviance
from sklearn.pipeline import make_pipeline, Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder
from sklearn.preprocessing import StandardScaler, KBinsDiscretizer, MinMaxScaler
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
import mlflow
from xgboost import XGBRegressor
from hyperopt import fmin, hp, tpe
from hyperopt import SparkTrials, STATUS_OK
from sklearn.model_selection import RepeatedKFold
import keras
import tensorflow as tf
from keras import Model, Sequential
from keras.layers import Dense, Dropout

########## Data ###########
shipments = sql('select * from prod_silver.arm_shipments').toPandas()

def kfold_loss(model, n_repeats=5, n_splits=8, loss=mean_absolute_error,df_train=None, y_train=None, sample_weight=None) : 
    """
    run repeated kfold cross validation & output average loss
    """
    scores = []
    kfold = RepeatedKFold(n_repeats=n_repeats, n_splits=n_splits)
    for train_id, val_id in kfold.split(df_train,y_train) :
        x_t, y_t = df_train.iloc[train_id], y_train.iloc[train_id]
        x_v, y_v = df_train.iloc[val_id], y_train.iloc[val_id]
        train_weight, val_weight = sample_weight.iloc[train_id], sample_weight.iloc[val_id]
        model.fit(x_t, y_t, regressor__sample_weight=train_weight)
        y_pred = np.clip(model.predict(x_v),1e-12,1e12)
        score = loss(y_v, y_pred, sample_weight=val_weight)
        scores.append(score)
    return np.mean(scores)

def train_model(model, preprocessor, params, df_train, y_train, **kwargs) :
    """
    train a model with a set of params and output loss
    """
    model_to_use = Pipeline(
        [
            ('preprocessor',preprocessor),
            ('regressor',model(**params))
        ]
    )
    loss = kfold_loss(model=model_to_use, df_train=df_train,y_train=y_train, **kwargs)
    return loss

def log_eval_model(model, preprocessor, best_params,df_train, y_train, df_test, y_test, train_weight=None, test_weight=None, **kwargs) :
    """
    use best parameters to fit a new model and save as mlflow run
    """
    if 'run_name' in kwargs : 
        run_name = kwargs['run_name']
    else :
        run_name is None
    best_model = Pipeline(
        [
            ('preprocessor',preprocessor),
            ('regressor',model(**best_params))
        ]
    )
    best_model.fit(df_train, y_train, regressor__sample_weight=train_weight)
    with mlflow.start_run(run_name=run_name) :
        y_pred = best_model.predict(df_test)
        mean_pd = mean_poisson_deviance(y_test, np.clip(y_pred,1e-12,1e12),sample_weight=test_weight)
        mean_ae = mean_absolute_error(y_test,y_pred,sample_weight=test_weight)
        mean_se = mean_squared_error(y_test, y_pred,sample_weight=test_weight)
        best_params['model'] = str(model)
        scores = {'mean_poisson_deviance':mean_pd, 'mean_absolute_error':mean_ae,
                 'mean_squared_error':mean_se}
        mlflow.log_metrics(scores)
        mlflow.log_params(best_params)
        mlflow.sklearn.log_model(best_model,'model')
        print(mean_pd, mean_ae, mean_se)
        return best_model
def translate_best_params(best_params, translate) : 
    """
    extract cleaned up version from search space
    if key is in translate dictionary, its value must either be
    a lookup dictionary, or a function - such as int()
    """
    outdict = {}
    for k,v in best_params.items() : 
        if k in translate : 
            if isinstance(translate[k],dict) : 
                add = translate[k][v]
            else : #function
                add = translate[k](v)
        else : 
            add = v
        outdict[k] = add
    return outdict
    

def get_rel_time(time:datetime) : 
    yr = time.year
    lowest, highest = datetime(yr, 1,1,0,0).toordinal(), datetime(yr,12,31,0,0).toordinal()
    ord_time = time.toordinal()
    rel = (ord_time - lowest) / (highest - lowest)
    return rel
#get_rel_time_col = np.vectorize(get_rel_time)
def get_rel_time_col(df) : 
    return df.apply(lambda x : pd.to_datetime(x).apply(get_rel_time),axis=1)
timetransform = FunctionTransformer(get_rel_time_col)

# COMMAND ----------

# MAGIC %md # Tree Fruit Model - Chile/Peru

# COMMAND ----------

# MAGIC %md ### GBT Model

# COMMAND ----------

sp_translate_gbt = {
    'max_iter':int,
    'max_depth':int,
    'max_leaf_nodes':int,
    'min_samples_leaf':int,
    'max_bins':int
}
search_space_gbt = {
    'learning_rate':hp.loguniform('learning_rate',-6,0),
    'l2_regularization':hp.loguniform('l2_regularization',-5,1),
    'max_iter':hp.quniform('max_iter',10,300,1),
    'max_depth':hp.quniform('max_depth',2,50,1),
    'max_leaf_nodes':hp.quniform('max_leaf_nodes',2,50,1),
    'min_samples_leaf':hp.quniform('min_samples_leaf',2,50,1),
    'max_bins':hp.quniform('max_bins',2,255,1)
}


processor = ColumnTransformer(
    [
        ('categorical_oh',OneHotEncoder(drop='if_binary',sparse=False,handle_unknown='ignore'),
         ['product','pod_region','container_40ft','container_type','atmosphere_control','direct_or_transhipment']),
        ('time_scaler',timetransform,['pol_etd','pod_eta']),
    ],
    remainder="drop",
)

df_train, df_test = train_test_split(shipments, test_size=0.3, random_state=98727)
y_train = df_train['claim_opened_probability']
y_test = df_test['claim_opened_probability']
exp_train = df_train['loads_shipments']
exp_test = df_test['loads_shipments']

def train_model_gbt(params) : 
    params = translate_best_params(params, sp_translate_gbt)
    params['loss'] = 'poisson'
    return train_model(model=HistGradientBoostingRegressor, 
                       preprocessor=processor, 
                       params=params, 
                       df_train=df_train, 
                       y_train=y_train,
                       sample_weight=exp_train,
                       n_repeats=4, 
                       n_splits=6,
                       loss=mean_poisson_deviance)

redo = False
if redo :
    best_params_gbt = fmin(fn=train_model_gbt,
                            space=search_space_gbt,
                            algo=tpe.suggest,
                            max_evals=64,
                            trials=SparkTrials(parallelism=4)
                           )
    best_params_translated_gbt = translate_best_params(best_params_gbt, sp_translate_gbt)
    best_params_translated_gbt['loss'] = 'poisson'
    gbt = log_eval_model(HistGradientBoostingRegressor, 
                         processor, 
                         best_params_translated_gbt, 
                         df_train,
                         y_train,
                         df_test,
                         y_test,
                         exp_train,
                         exp_test,
                         run_name='GBT Regression silver')
else : 
    gbt = mlflow.sklearn.load_model('runs:/c5d92808e7d740caaab8c51cb59d937e/model')

# COMMAND ----------

y_pred_gbt = gbt.predict(df_test)
df_test['y_pred_gbt'] = np.clip(y_pred_gbt,1e-12,1e12)

# COMMAND ----------

# MAGIC %md ### Neural Net

# COMMAND ----------

inner_activations=['relu','tanh']
final_activations=['sigmoid','exponential']
optimizers = [tf.keras.optimizers.Adam,tf.keras.optimizers.Adamax,tf.keras.optimizers.SGD]
search_space_nn = {
    'learning_rate':hp.loguniform('learning_rate',-6,0),
    'l1_neurons':hp.quniform('l1_neurons',1,20,1),
    'l2_neurons':hp.qloguniform('l2_neurons',-6,3,1),
    'l3_neurons':hp.qloguniform('l3_neurons',-6,2,1),
    'inner_activation':hp.choice('inner_activation',inner_activations),
    'final_activation':hp.choice('final_activation',final_activations),
    'optimizer':hp.choice('optimizer',optimizers)
}

sp_translate_nn = {
    'l1_neurons':int,
    'l2_neurons':int,
    'l3_neurons':int,
    'inner_activation':dict(zip(range(2),inner_activations)),
    'final_activation':dict(zip(range(2),final_activations)),
    'optimizer':dict(zip(range(3),optimizers))
}

processor = gbt[0]
X_train = processor.transform(df_train)
ndim=X_train.shape[1]
def make_nn_model(params) : 
    """
    input dictionary of params & return compiled model
    """
    lr = params['learning_rate']
    optimizer = params['optimizer']
    l1_n = params['l1_neurons']
    l2_n = params['l2_neurons']
    l3_n = params['l3_neurons']
    inner_activation = params['inner_activation']
    final_activation = params['final_activation']
    model = Sequential()
    model.add(Dense(l1_n, input_shape=(ndim,),activation=inner_activation))
    if l2_n > 0 : 
        model.add(Dense(l2_n,activation=inner_activation))
    if l3_n > 0 : 
        model.add(Dense(l3_n,activation=inner_activation))
    model.add(Dense(1,activation=final_activation))
    model.compile(loss='poisson', optimizer=optimizer(learning_rate=lr),
                 metrics=[tf.keras.metrics.Poisson(),tf.keras.metrics.MeanSquaredError(),tf.keras.metrics.MeanAbsoluteError()])
    return model

def kfold_loss_keras(model, n_repeats=5, n_splits=8, loss=mean_absolute_error,df_train=None, y_train=None, sample_weight=None) : 
    """
    run repeated kfold cross validation & output average loss
    """
    scores = []
    kfold = RepeatedKFold(n_repeats=n_repeats, n_splits=n_splits)
    for train_id, val_id in kfold.split(df_train,y_train) :
        x_t, y_t = df_train.iloc[train_id], y_train.iloc[train_id]
        x_v, y_v = df_train.iloc[val_id], y_train.iloc[val_id]
        train_weight, val_weight = sample_weight.iloc[train_id], sample_weight.iloc[val_id]
        model.fit(x_t, y_t, sample_weight=train_weight,batch_size=128, epochs=20,validation_split=0.1)
        y_pred = np.clip(model.predict(x_v),1e-12,1e12)
        score = loss(y_v, y_pred, sample_weight=val_weight)
        scores.append(score)
    return np.mean(scores)

def train_model_keras(model, preprocessor, params, df_train, y_train, **kwargs) :
    """
    train a model with a set of params and output loss
    """
    model_to_use = Pipeline(
        [
            ('preprocessor',preprocessor),
            ('regressor',model)
        ]
    )
    X_train = processor.transform(df_train)
    ndim=X_train.shape[1]
    loss = kfold_loss_keras(model=model_to_use[1], df_train=pd.DataFrame(X_train),y_train=y_train, **kwargs)
    return loss

def log_eval_model_keras(preprocessor, best_params,df_train, y_train, df_test, y_test, train_weight=None, test_weight=None, **kwargs) :
    """
    use best parameters to fit a new model and save as mlflow run
    """
    if 'run_name' in kwargs : 
        run_name = kwargs['run_name']
    else :
        run_name is None
    model = make_nn_model(best_params)
    best_model = Pipeline(
        [
            ('preprocessor',preprocessor),
            ('regressor',model)
        ]
    )
    best_model.fit(df_train, y_train, regressor__sample_weight=train_weight,
                  regressor__batch_size=128, regressor__epochs=20)
    with mlflow.start_run(run_name=run_name) :
        y_pred = best_model.predict(df_test)
        mean_pd = mean_poisson_deviance(y_test, np.clip(y_pred,1e-12,1e12),sample_weight=test_weight)
        mean_ae = mean_absolute_error(y_test,y_pred,sample_weight=test_weight)
        mean_se = mean_squared_error(y_test, y_pred,sample_weight=test_weight)
        best_params['model'] = str(model)
        scores = {'mean_poisson_deviance':mean_pd, 'mean_absolute_error':mean_ae,
                 'mean_squared_error':mean_se}
        mlflow.log_metrics(scores)
        mlflow.log_params(best_params)
        #mlflow.sklearn.log_model(best_model[0],'processor_model')
        mlflow.keras.log_model(best_model[1],'nn_model')
        print(mean_pd, mean_ae, mean_se)
        return best_model

def train_model_nn(params) : 
    try : 
        params = translate_best_params(params, sp_translate_nn)
    except : 
        pass
    params['loss'] = 'poisson'
    model = make_nn_model(params)
    return train_model_keras(model=model, 
                       preprocessor=processor, 
                       params=params, 
                       df_train=df_train, 
                       y_train=y_train,
                       sample_weight=exp_train,
                       n_repeats=4, 
                       n_splits=6,
                       loss=mean_poisson_deviance)
    
redo = False
if redo : 
    best_params_nn = fmin(fn=train_model_nn,
                            space=search_space_nn,
                            algo=tpe.suggest,
                            max_evals=64,
                            trials=SparkTrials(parallelism=4)
                           )
    best_params_translated = translate_best_params(best_params_nn, sp_translate_nn)
    nn = log_eval_model_keras(processor,
                              best_params_translated,
                              df_train,
                              y_train,
                              df_test,
                              y_test,
                              exp_train,exp_test,
                              run_name='Neural Network Regression silver')
else : 
    nn = mlflow.keras.load_model('runs:/e1c0b903e0bc4596b65981418f264df8/nn_model')

# COMMAND ----------

if redo : 
    y_pred_nn = nn.predict(df_test)
    df_test['y_pred_nn'] = np.clip(y_pred_nn,1e-12,1e12)
else : 
    y_pred_nn = nn.predict(processor.transform(df_test))
    df_test['y_pred_nn'] = np.clip(y_pred_nn,1e-12,1e12)

# COMMAND ----------

# MAGIC %md ## Ensemble model
# MAGIC 
# MAGIC just storing averages

# COMMAND ----------

df_test['y_pred_ens'] = (df_test['y_pred_nn'] + df_test['y_pred_gbt'])/2.

# COMMAND ----------

# MAGIC %md ## Prediction scoring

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
        if sample_weight is None : 
            weights=None
        else : 
            weights = sample_weight[idx_sort][sl]
        y_pred_bin[n] = np.average(y_pred[idx_sort][sl], weights=weights)
        y_true_bin[n] = np.average(y_true[idx_sort][sl], weights=weights)
    return bin_centers, y_true_bin, y_pred_bin


print(f"Actual number of claims: {df_test['claim_opened_probability'].sum()}")
fig, ax = plt.subplots(nrows=1, ncols=3, figsize=(20, 8))
plt.subplots_adjust(wspace=0.3)

for axi, model in zip(ax.ravel(), ['y_pred_gbt','y_pred_nn','y_pred_ens']):
    y_pred = df_test[model].values
    y_true = df_test["claim_opened_probability"].values
    exposure = df_test['loads_shipments'].values#np.ones(len(y_true))#df_test["Exposure"].values
    q, y_true_seg, y_pred_seg = _mean_frequency_by_risk_group(
        y_true, y_pred, sample_weight=exposure, n_bins=10
    )

    # Name of the model after the estimator used in the last step of the
    # pipeline.
    print(f"Predicted number of claims by {model}: {np.sum(y_pred * exposure):.1f}")
    print(f"\tMSE (calibration error) {mean_squared_error(y_true_seg, y_pred_seg)}")

    axi.plot(q, y_pred_seg, marker="x", linestyle="--", label="predictions")
    axi.plot(q, y_true_seg, marker="o", linestyle="--", label="observations")
    axi.set_xlim(0, 1.0)
    axi.set_ylim(0, 0.1)
    axi.set(
        title=model,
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

for model in ['y_pred_gbt','y_pred_nn','y_pred_ens']:
    y_pred = df_test[model].values
    cum_exposure, cum_claims = lorenz_curve(
        df_test["claim_opened_probability"], y_pred, df_test['loads_shipments'].astype(np.float64)
    )
    gini = 1 - 2 * auc(cum_exposure, cum_claims)
    label = "{} (Gini: {:.2f})".format(model, gini)
    ax.plot(cum_exposure, cum_claims, linestyle="-", label=label)

# Oracle model: y_pred == y_test
cum_exposure, cum_claims = lorenz_curve(
    df_test["claim_opened_probability"], df_test["claim_opened_probability"], df_test['loads_shipments'].astype(np.float64)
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
plt.show()

# COMMAND ----------

# MAGIC %md ## Save results

# COMMAND ----------

save_again = False
if save_again : 
    tables_path = project_dir('arm/model_tables')
    Path(tables_path).mkdir(exist_ok=True)
    df_train.to_parquet(os.path.join(tables_path,'df_train'))
    df_test.to_parquet(os.path.join(tables_path,'df_test'))

# COMMAND ----------

products = ['almonds without a shell', 'apple', 'avocado', 'banana', 'blueberry', 'cantaloupe', 'cassava (spanish common name yuca)',
 'castanes', 'cherry', 'citrus', 'dehydrated chamomile', 'fertilizer', 'frozen', 'frozen avocado', 'frozen mango',
 'frozen orange pulp', 'frozen pineapple', 'general load', 'granados', 'grape', 'kion', 'kiwifruit', 'malanga',
 'mango', 'nfc juice', 'pear', 'pineapple', 'plum', 'raisin', 'rosehip', 'stone fruit', 'tuberculos',
 'vid seedlings', 'walnut', 'watermelon']
regions = ['Africa', 'Asia', 'Brasil', 'Canada Este', 'Canada Oeste', 'Caribe', 'Costa Este Sud America',
 'Costa Oeste Sud America', 'Europa', 'India', 'Medio Oriente', 'Mediterraneo', 'Mexico',
 'Oceania', 'Rusia', 'USA Costa Este', 'USA Costa Oeste']
container_ls = [0,1]
container_ts = ['RF AC','HC DRY','RF','OT','STD DRY']
atmospheres = ['Daikin CA', 'EXTRAFRESH', 'Extrafresh Plus', 'LIVENTUS', 'Maxtend', 'PURFRESH', 'Purafresh',
 'SIN AC', 'STARCARE', 'Smartcare', 'Starcool', 'XTENDFRESH', 'None']
directs = [0,1]


def create_data(product=None, region=None, container_l=None, container_t=None, atmosphere=None, direct=None, time0=None, time1=None) : 
    """
    create record with all values filled to predict on dataframe
    """
    assert product in products or product is None, f"Product must be one of {', '.join(products)}, not {product}"
    assert region in regions or region is None, f"Region must be one of {', '.join(regions)}, not {region}"
    assert container_l in container_ls or container_l is None, f"container_l must be 0 (20ft) or 1 (40ft), not {container_l}"
    assert container_t in container_ts or container_t is None, f"container_t must be one of {', '.join(container_ts)}, not {container_t}"
    assert atmosphere in atmospheres or atmosphere is None, f"atmosphere must be one of {', '.join(atmospheres)}, not {atmosphere}"
    assert direct in directs or direct is None, f"Direct must be 0 (transhipment) or 1 (direct)"
    
    data_dict = {'product':[product],'pod_region':[region],'container_40ft':[container_l],
                 'container_type':[container_t],'atmosphere_control':[atmosphere],
                 'direct_or_transhipment':[direct],'pol_etd':[time0],'pod_eta':[time1]}
    return pd.DataFrame(data_dict)

def create_data_with_unknowns(product=None, region=None, container_l=None, container_t=None, 
                              atmosphere=None, direct=None, time=None,
                              n_samples=1000, data=None) :
    """
    create dataset with relatively representative distribution of unknown features
    assumes independence of unknown features
    you could super speed this thing up
    """
    assert product is not None or region is not None
    if product is not None : 
        product_df = data[data['product']==product]
    else : 
        product_df = data.copy()
    if region is not None : 
        region_df = data[data['pod_region']==region]
    else : 
        region_df = data.copy()
    prod_reg_df = data[(data['product']==product)&(data['pod_region']==region)]
    dfs = []
    if container_l is None : 
        container_l_sample = product_df['container_40ft'].sample(n_samples, replace=True).values
    else :
        container_l_sample = np.array([container_l]*n_samples)
    if container_t is None : 
        container_t_sample = product_df['container_type'].sample(n_samples, replace=True).values
    else :
        container_t_sample = np.array([container_t]*n_samples)
    if atmosphere is None : 
        atmosphere_sample = product_df['atmosphere_control'].sample(n_samples, replace=True).values
    else : 
        atmosphere_sample = np.array([atmosphere]*n_samples)
    if direct is None : 
        direct_sample = region_df['direct_or_transhipment'].sample(n_samples, replace=True).values
    else : 
        direct_sample = np.array([direct]*n_samples)
    if time is None : 
        time_sample = product_df[['pol_etd','pod_eta']].sample(n_samples, replace=True).values
        time_sample0, time_sample1 = time_sample[:,0], time_sample[:,1]
    else : 
        time_sample0, time_sample1 = np.array([time]*n_samples),np.array([time]*n_samples)
    if region is None : 
        region_use = product_df['pod_region'].sample(n_samples, replace=True).values
    else : 
        region_use = np.array([region]*n_samples)
    if product is None : 
        product_use = region_df['product'].sample(n_samples, replace=True).values
    else : 
        product_use = np.array([product]*n_samples)
    
    data_func = pd.concat([create_data(*x) for x in zip(product_use, region_use, container_l_sample, 
                                                        container_t_sample, atmosphere_sample, direct_sample, 
                                                        time_sample0, time_sample1)],
                         axis=0)
    return data_func

# COMMAND ----------

from itertools import product
save_loc = 'prod_bronze.arm_chile_peru_fruit_predictions'
save_again = False

if save_again : 
    dfs = []
    for frt, reg in product(products,regions) : # slow af
        dfs.append(create_data_with_unknowns(frt,reg,data=shipments))
    df_out = pd.concat(dfs, axis=0)
    # also slow af
    df_out['prediction_gbt'] = gbt.predict(df_out)
    df_out['prediction_nn'] = nn.predict(processor.transform(df_out))
    df_out['prediction_ensemble'] = (df_out['prediction_gbt'] + df_out['prediction_nn']) / 2.
    spark_df = spark.createDataFrame(df_out)
    (
        spark_df
        .write
        .format('delta')
        .mode('overwrite')
        .saveAsTable(save_loc)
    )
else : 
    spark_df = sql('select * from prod_bronze.arm_chile_peru_fruit_predictions')

# COMMAND ----------

# MAGIC %md # Credibility Blend

# COMMAND ----------

emperical_mean = (shipments['claim_opened_probability']*shipments['loads_shipments']).sum()/shipments['loads_shipments'].sum()
emperical_mean
emperical_std = np.std(shipments['claim_opened_probability']) # not perfect but good enough
full_threshold = int((emperical_std/emperical_mean)**2 * (1.645/0.1)**2)

# COMMAND ----------

volume = shipments['product'].value_counts().to_dict()
def credibility_blend_predictions(df, prediction_field, product_field, credibility_thresh, volume, default) : 
    """
    take a vector of predictions & blend to credibility threshold
    """
    Z = {k : np.min((1,np.sqrt(v / credibility_thresh))) for k,v in volume.items()}
    Z_not = {k : (1 - v) for k,v in Z.items()}
    df['weight_prod'] = df[product_field].replace(Z)
    df['weight_other'] = df[product_field].replace(Z_not)
    df[prediction_field+'_cred_blend'] = df['weight_prod'] * df[prediction_field] + df['weight_other'] * default
    return df
df = spark_df.toPandas()
cur_df = df.copy()
df = credibility_blend_predictions(df, 'prediction_ensemble', 'product', full_threshold, volume,emperical_mean)

# COMMAND ----------

update_credibility_blend = True
save_loc = 'prod_bronze.arm_chile_peru_fruit_predictions'
if update_credibility_blend : 
    save_cred_df = spark.createDataFrame(df)
    (
        save_cred_df
        .write
        .format('delta')
        .mode('overwrite')
        .option('overwriteSchema','true')
        .saveAsTable(save_loc)
    )

# COMMAND ----------

# MAGIC %md # Global model
# MAGIC 
# MAGIC Make a "global" model that doesn't assume origin/destination is Chile/Peru
# MAGIC 
# MAGIC Features would include : 
# MAGIC  - Direct/Transhipment
# MAGIC  - Fruit
# MAGIC  - Length of trip
# MAGIC  - end location

# COMMAND ----------

shipments,df_train, df_test
