# Databricks notebook source
# MAGIC %run "./01_model_utils"

# COMMAND ----------

match_pd

# COMMAND ----------

match_pd['clm_line_counter_All'].value_counts(normalize=True).sort_index().cumsum() # most often zero claims, but not always 1

# COMMAND ----------

# MAGIC %md # modeling frequency
# MAGIC 
# MAGIC This first model uses the aggregated shipment dataset (aggregated by exact matches on POL, POD, ETA, Product, Shipper, Vessel)
# MAGIC 
# MAGIC It aims to estimate the clm_line_counter_All (any reported loss, whether paid or not) field based on product type (one-hot encoded), Destination region (one-hot encoded), and time (continuous)
# MAGIC 
# MAGIC The claim line counter is assumed a poisson variable, scaled by number of embarques
# MAGIC 
# MAGIC The aggregated dataset has about 10k records, with a few hundred losses
# MAGIC 
# MAGIC The models used are a linear poisson regressor glm and the HistGradientBoostingRegressor with a poisson loss function

# COMMAND ----------

from sklearn.linear_model import PoissonRegressor
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_tweedie_deviance
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error,mean_poisson_deviance
import mlflow
from xgboost import XGBRegressor
from hyperopt import fmin, hp, tpe
from hyperopt import SparkTrials, STATUS_OK
from sklearn.model_selection import RepeatedKFold

X_train, X_test, y_train, y_test, exp_train, exp_test = preprocess_data(14, 12, False, True, match_pd=match_pd, endog_column='clm_line_counter_All', random_state=984520149)#false for unknown exposure
exp_train, exp_test = np.clip(exp_train,1,None), np.clip(exp_test,1,None)
freq_train = y_train / exp_train
freq_test = y_test / exp_test

# COMMAND ----------

def kfold_loss(model, n_repeats=5, n_splits=8, loss=mean_absolute_error,X_train=X_train, y_train=y_train, sample_weight=None) : 
    """
    run repeated kfold cross validation & output average loss
    """
    scores = []
    kfold = RepeatedKFold(n_repeats=n_repeats, n_splits=n_splits)
    for train_id, val_id in kfold.split(X_train, y_train) :
        x_t, y_t = X_train.iloc[train_id], y_train.iloc[train_id]
        x_v, y_v = X_train.iloc[val_id], y_train.iloc[val_id]
        train_weight, val_weight = sample_weight.iloc[train_id], sample_weight.iloc[val_id]
        model.fit(x_t, y_t, sample_weight=train_weight)
        y_pred = np.clip(model.predict(x_v),1e-12,1e12)
        score = loss(y_v, y_pred, sample_weight=val_weight)
        scores.append(score)
    return np.mean(scores)
#kfold_loss(HistGradientBoostingRegressor(loss='poisson'), n_repeats=4, n_splits=6)

def train_model(model, params, X_train, y_train, **kwargs) :
    """
    train a model with a set of params and output loss
    """
    model_to_use = model(**params)
    loss = kfold_loss(model_to_use, X_train=X_train, y_train=y_train, **kwargs)
    return loss

def log_eval_model(model, best_params,X_train, y_train, X_test, y_test, train_weight=None, test_weight=None, **kwargs) :
    """
    use best parameters to fit a new model and save as mlflow run
    """
    if 'run_name' in kwargs : 
        run_name = kwargs['run_name']
    else :
        run_name is None
    best_model = model(**best_params)
    best_model.fit(X_train, y_train, sample_weight=train_weight)
    with mlflow.start_run(run_name=run_name) :
        y_pred = best_model.predict(X_test)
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


# COMMAND ----------

# MAGIC %md # Basic Poisson Regression

# COMMAND ----------

sp_pois_translate = {
    'fit_intercept':{0:True,1:False}
}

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

search_space_pois = {
    'alpha':hp.loguniform('alpha',-6,2),
    'fit_intercept':hp.choice('fit_intercept',[True,False])
}

def train_model_pois(params) : 
    return train_model(PoissonRegressor, params, X_train, freq_train,sample_weight=exp_train,
                       n_repeats=4, 
                       n_splits=6,
                       loss=mean_poisson_deviance)

best_params_pois = fmin(fn=train_model_pois,
                        space=search_space_pois,
                        algo=tpe.suggest,
                        max_evals=16,
                        trials=SparkTrials(parallelism=2)
                       )
best_params_translated = translate_best_params(best_params_pois, sp_pois_translate)
pois = log_eval_model(PoissonRegressor, best_params_translated,X_train,freq_train,X_test,freq_test,exp_train,exp_test,run_name='PoissonRegression')

# COMMAND ----------

# MAGIC %md #gradient boosting (sklearn)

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

def train_model_gbt(params) : 
    params = translate_best_params(params, sp_translate_gbt)
    params['loss'] = 'poisson'
    return train_model(HistGradientBoostingRegressor, params, X_train, freq_train,sample_weight=exp_train,
                       n_repeats=4, 
                       n_splits=6,
                       loss=mean_poisson_deviance)
redo = False #this takes some time for hyperparameter tuning
if redo : 
    best_params_gbt = fmin(fn=train_model_gbt,
                            space=search_space_gbt,
                            algo=tpe.suggest,
                            max_evals=64,
                            trials=SparkTrials(parallelism=4)
                           )
    best_params_translated_gbt = translate_best_params(best_params_gbt, sp_translate_gbt)
    best_params_translated_gbt['loss'] = 'poisson'
    gbt = log_eval_model(HistGradientBoostingRegressor, best_params_translated_gbt,X_train,freq_train,X_test,freq_test,exp_train,exp_test,run_name='GBT Regression')
else : 
    logged_model = 'runs:/ec94f463e12e40aabe3b895e11c3c009/model'
    # Load model as a PyFuncModel.
    gbt = mlflow.pyfunc.load_model(logged_model)

# COMMAND ----------

y_pred_pois = pois.predict(X_test)
y_pred_gbt = gbt.predict(X_test)
test = X_test.copy()
test['y_true'] = y_test
test['y_true_freq'] = freq_test
test['y_pred_pois'] = y_pred_pois
test['y_pred_gbt'] = np.clip(y_pred_gbt,1e-12,None)

# COMMAND ----------

plt.figure(figsize=(20,8))
plt.scatter(test['time'],test['y_true_freq'])
plt.scatter(test['time'],test['y_pred_pois'])
plt.scatter(test['time'],test['y_pred_gbt'])
plt.legend(['true','poisson','gbt'])
plt.show()

# COMMAND ----------

prods = ['product_grape', 'product_apple', 'product_pineapple',
       'product_blueberry', 'product_citrus', 'product_walnut',
       'product_kiwifruit', 'product_pear', 'product_stone fruit',
       'product_avocado', 'product_kion',
       'product_cassava (spanish common name yuca)', 'product_cherry','product_plum']
for c in prods : 
    data=test[test[c]==1]
    plt.figure(figsize=(20,8))
    plt.scatter(data['time'],data['y_true_freq'])
    plt.scatter(data['time'],data['y_pred_pois'])
    plt.scatter(data['time'],data['y_pred_gbt'])
    plt.legend(['true','poisson','gbt'])
    plt.title(c)
    plt.show()

# COMMAND ----------

regs = ['region_Europa', 'region_Asia', 'region_USA Costa Este',
       'region_Mediterraneo', 'region_Costa Oeste Sud America',
       'region_USA Costa Oeste', 'region_Medio Oriente', 'region_Rusia',
       'region_Costa Este Sud America','region_India','region_Canada Este',
       'region_Caribe']
for c in regs : 
    data=test[test[c]==1]
    plt.figure(figsize=(20,8))
    plt.scatter(data['time'],data['y_true_freq'])
    plt.scatter(data['time'],data['y_pred_pois'])
    plt.scatter(data['time'],data['y_pred_gbt'])
    plt.legend(['true','poisson','gbt'])
    plt.title(c)
    plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC stolen from <a href="https://scikit-learn.org/stable/auto_examples/linear_model/plot_poisson_regression_non_normal_loss.html#sphx-glr-auto-examples-linear-model-plot-poisson-regression-non-normal-loss-py">here</a>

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


print(f"Actual number of claims: {test['y_true_freq'].sum()}")
fig, ax = plt.subplots(nrows=1, ncols=2, figsize=(12, 8))
plt.subplots_adjust(wspace=0.3)

for axi, model in zip(ax.ravel(), [pois, gbt]):
    y_pred = np.clip(model.predict(X_test),1e-12,1e12)
    y_true = test["y_true_freq"].values
    exposure = exp_test.values#None#df_test["Exposure"].values
    q, y_true_seg, y_pred_seg = _mean_frequency_by_risk_group(
        y_true, y_pred, sample_weight=exposure, n_bins=10
    )

    # Name of the model after the estimator used in the last step of the
    # pipeline.
    print(f"Predicted number of claims by {model}: {np.sum(y_pred * 1):.1f}")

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

# MAGIC %md #### Poisson GLM underpredicts due to overdispersion
# MAGIC 
# MAGIC glm under/overpredicts sometimes. mostly overpredicts for low risks & severely underpredicts for high risks
# MAGIC 
# MAGIC boosted trees do a little better accross the board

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

for model in [pois, gbt]:
    y_pred = np.clip(model.predict(X_test),1e-12,1e12)
    cum_exposure, cum_claims = lorenz_curve(
        test["y_true_freq"], y_pred, exp_test.astype(np.float64)#np.ones(len(test['y_true']))
    )
    gini = 1 - 2 * auc(cum_exposure, cum_claims)
    label = "{} (Gini: {:.2f})".format(model, gini)
    ax.plot(cum_exposure, cum_claims, linestyle="-", label=label)

# Oracle model: y_pred == y_test
cum_exposure, cum_claims = lorenz_curve(
    test["y_true_freq"], test["y_true_freq"], exp_test.astype(np.float64)#np.ones(len(test['y_true']))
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

for c in prods : 
    data=test[test[c]==1]
    print(f"{c}, test size {data.shape[0]}")
    print(data[['y_true_freq','y_pred_pois','y_pred_gbt']].mean())
    print("\n")

# COMMAND ----------

# train & test are not balanced in terms of fruit exposure
for c in prods : 
    y_train
    data=freq_train[X_train[c]==1]
    print(f"{c}, train size {data.shape[0]}")
    print(data.mean())
    print("\t")

# COMMAND ----------

y_train.mean(), y_test.mean(), freq_train.mean(), freq_test.mean()

# COMMAND ----------

freq_train.max()

# COMMAND ----------

# MAGIC %md 
# MAGIC # Use Bigger dataset
# MAGIC 
# MAGIC This model uses the expanded dataset, where each shipment row is translated back to the original data set (see insurance/ARM/data_ingestion/ingest_04_shipment_match_supplement)
# MAGIC 
# MAGIC It uses one-hot encoded categorical features for product & region as before, but also includes equipo (container size), atmosphere, and if the journey is direct or not. Time is also a continuous feature.
# MAGIC 
# MAGIC The underwriter probably won't know the added features, but it gives us opportunity to explore a wider range of predictions from the model. 
# MAGIC 
# MAGIC A disadvantage to this approach is I do not know which container a claim ties to (only its exact matches) so the claim(s) is spread accross identical shipments (identical based on POL,POD,time, etc., but not necessarily container, atmosphere, etc.)
# MAGIC 
# MAGIC The results are similar & the additional features do not provide much lift in terms of accuracy, but we gain prediction intervals by varying container size, atmosphere, etc.
# MAGIC 
# MAGIC ## TODO - Use the silver table

# COMMAND ----------

match_expand = spark.read.table('prod_bronze.arm_match_df_expanded').filter(col('model')=='average_proba')
match_pd_big = match_expand.toPandas()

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
        #('pass_thru_numerical','passthrough',['Emb']) #big shipment overall or not? # different than Emb_line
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


y_pred_pois = poisson_pipe.predict(df_test)
y_pred_gbt = gbt_pipe.predict(df_test)

df_test['pred_pois'] = y_pred_pois
df_test['pred_gbt'] = y_pred_gbt

# COMMAND ----------

pois_mae = mean_absolute_error(df_test['clm_line_counter_All_rate'],df_test['pred_pois'],sample_weight=df_test['Emb_line'])
pois_mse = mean_squared_error(df_test['clm_line_counter_All_rate'],df_test['pred_pois'],sample_weight=df_test['Emb_line'])
pois_mpd = mean_poisson_deviance(df_test['clm_line_counter_All_rate'],df_test['pred_pois'],sample_weight=df_test['Emb_line'])

print(
    "Poisson GLM Model",
    pois_mae,
    pois_mse,
    pois_mpd
)

gbrt_mae = mean_absolute_error(df_test['clm_line_counter_All_rate'],df_test['pred_gbt'],sample_weight=df_test['Emb_line'])
gbrt_mse = mean_squared_error(df_test['clm_line_counter_All_rate'],df_test['pred_gbt'],sample_weight=df_test['Emb_line'])
gbrt_mpd = mean_poisson_deviance(df_test['clm_line_counter_All_rate'],df_test['pred_gbt'],sample_weight=df_test['Emb_line'])

print(
    "Poisson GBRT Model",
    gbrt_mae,
    gbrt_mse,
    gbrt_mpd
)

with mlflow.start_run(run_name='poisson_bigger') : 
    mlflow.log_metrics({'mse':pois_mse,'mae':pois_mae,'mpd':pois_mpd})
    mlflow.log_params({'alpha':0.01})
    mlflow.sklearn.log_model(poisson_pipe,'model')
    
with mlflow.start_run(run_name='gbrt_bigger') : 
    mlflow.log_metrics({'mse':gbrt_mse,'mae':gbrt_mae,'mpd':gbrt_mpd})
    mlflow.log_params({'learning_rate':0.0289,
                       'l2_regularization':0.07,
                       'max_bins':244,
                       'max_depth':35,
                       'max_iter':142,
                       'max_leaf_nodes':6,
                       'min_samples_leaf':20,
                       'loss':'poisson'})
    mlflow.sklearn.log_model(gbt_pipe,'model')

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
    print(f"\tMSE (calibration error) {mean_squared_error(y_true_seg, y_pred_seg)}")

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
plt.tight_layout() #slightly overpredicts on both models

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
plt.show()

# COMMAND ----------

# MAGIC %md ## Examine predictions

# COMMAND ----------

df_test

# COMMAND ----------

df_test.groupby(['direct'])[['clm_line_counter_All_rate','pred_pois','pred_gbt']].describe().T

# COMMAND ----------

df_test.groupby(['product'])[['clm_line_counter_All_rate','pred_pois','pred_gbt']].describe().T.loc[:,['apple','blueberry','cherry','citrus','grape','pineapple','plum','stone fruit']]

# COMMAND ----------

df_test.groupby(['Region_POD'])[['clm_line_counter_All_rate','pred_pois','pred_gbt']].describe().T#.loc[:,['apple','blueberry','cherry','citrus','grape','pineapple','plum','stone fruit']]

# COMMAND ----------

products = [x[8:] for x in prods]
for c in products : 
    data=df_test[df_test['product']==c]
    plt.figure(figsize=(20,8))
    plt.scatter(data['POD_ETA'],data['clm_line_counter_All_rate'])
    plt.scatter(data['POD_ETA'],data['pred_pois'])
    plt.scatter(data['POD_ETA'],data['pred_gbt'])
    plt.legend(['true','poisson','gbt'])
    plt.title(c)
    plt.show()

# COMMAND ----------

regions = [x[7:] for x in regs]
for c in regions : 
    data=df_test[df_test['Region_POD']==c]
    plt.figure(figsize=(20,8))
    plt.scatter(data['POD_ETA'],data['clm_line_counter_All_rate'])
    plt.scatter(data['POD_ETA'],data['pred_pois'])
    plt.scatter(data['POD_ETA'],data['pred_gbt'])
    plt.legend(['true','poisson','gbt'])
    plt.title(c)
    plt.show()

# COMMAND ----------

# MAGIC %md 
# MAGIC ### See if you can build a better Keras model
# MAGIC 
# MAGIC I used a small NN just to see how the keras API would work with this kind of regression problem and it actually performed quite similar to the boosted trees. The output layer needs an exponential activation function for there to be decent accuracy. Because of this, it slightly underpredicts low risks, but does a good job predicting medium/high risks. The ensemble of the small NN & the boosted trees is well calibrated, but has poor explainability.

# COMMAND ----------

import keras
import tensorflow as tf
from keras import Model, Sequential
from keras.layers import Dense, Dropout

model = Sequential()
X_train = processor.fit_transform(df_train)
X_test = processor.transform(df_test)

ndim = X_train.shape[1]

model.add(Dense(6, input_shape=(ndim,),activation='relu'))
#model.add(Dropout(0.2, seed=894561))
model.add(Dense(3, activation='relu'))
model.add(Dense(1, activation='exponential'))
model.compile(loss='poisson', optimizer=tf.keras.optimizers.Adam(learning_rate=0.9*1e-2),
             metrics=[tf.keras.metrics.Poisson(),tf.keras.metrics.MeanSquaredError(),tf.keras.metrics.MeanAbsoluteError()])
model.summary()

# COMMAND ----------

y_train = df_train['clm_line_counter_All_rate'].values
y_test = df_test['clm_line_counter_All_rate'].values
model.fit(X_train, y_train, batch_size=128, epochs=30,validation_split=0.1,sample_weight=df_train['Emb_line'].values)

# COMMAND ----------

y_pred_nn = np.clip(model.predict(X_test),1e-12,None)
mpd = mean_poisson_deviance(y_test, y_pred_nn, sample_weight=df_test['Emb_line'].values)
mse = mean_squared_error(y_test, y_pred_nn, sample_weight=df_test['Emb_line'].values)
mae = mean_absolute_error(y_test, y_pred_nn, sample_weight=df_test['Emb_line'].values)
mpd, mse, mae
# performs somewhere in between the models

# COMMAND ----------

df_test['pred_nn'] = y_pred_nn
df_test['pred_ens'] = (df_test['pred_gbt']+df_test['pred_nn'])/2.
with mlflow.start_run(run_name='neuralnet') : 
    mlflow.log_metrics({'mean_poisson_deviance':mpd,'mean_absolute_error':mae,'mean_squared_error':mse})
    mlflow.keras.log_model(model, 'model')

# COMMAND ----------

print(f"Actual number of claims: {df_test['clm_line_counter_All_rate'].sum()}")
fig, ax = plt.subplots(nrows=1, ncols=4, figsize=(20, 8))
plt.subplots_adjust(wspace=0.3)

for axi, model in zip(ax.ravel(), ['pred_pois','pred_gbt','pred_nn','pred_ens']):
    y_pred = df_test[model].values
    y_true = df_test["clm_line_counter_All_rate"].values
    exposure = df_test['Emb_line'].values#np.ones(len(y_true))#df_test["Exposure"].values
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

fig, ax = plt.subplots(figsize=(8, 8))

for model in ['pred_pois','pred_gbt','pred_nn','pred_ens']:
    y_pred = df_test[model].values
    cum_exposure, cum_claims = lorenz_curve(
        df_test["clm_line_counter_All_rate"], y_pred, df_test['Emb_line'].astype(np.float64)#np.ones(len(y_pred))#df_test["Exposure"]
    )
    gini = 1 - 2 * auc(cum_exposure, cum_claims)
    label = "{} (Gini: {:.2f})".format(model, gini)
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
plt.show()
