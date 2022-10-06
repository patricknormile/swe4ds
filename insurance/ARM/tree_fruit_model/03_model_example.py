# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

# MAGIC %md # Import models

# COMMAND ----------

import mlflow
gbrt_logged_model = 'runs:/075d96e8647e40c99d50b666de5023ef/model'
nn_logged_model = 'runs:/a472c34be2054433b4c3bed0449628d7/model'
# Load model as a PyFuncModel.
gbrt_model = mlflow.pyfunc.load_model(gbrt_logged_model)
gbrt_sk_model = mlflow.sklearn.load_model(gbrt_logged_model)
nn_model = mlflow.pyfunc.load_model(nn_logged_model)
nn_keras_model = mlflow.keras.load_model(nn_logged_model)

# COMMAND ----------

# MAGIC %md # Create Row for Prediction

# COMMAND ----------

match_expand = spark.read.table('prod_bronze.arm_match_df_expanded').filter(col('model')=='average_proba')
match_pd_big = match_expand.toPandas()
import re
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
from datetime import datetime

processor = gbrt_sk_model[0]
df_train, df_test = train_test_split(match_pd_big, test_size=0.3, random_state=98727)
df_train
X_train = processor.fit_transform(df_train)
X_test = processor.transform(df_test)
col_names = processor.get_feature_names_out()
products = [re.sub('categorical_oh__product_','',x) for x in col_names if 'categorical_oh__product_' in x]
regions = [re.sub('categorical_oh__Region_POD_','',x) for x in col_names if 'categorical_oh__Region_POD_' in x]
equipos = [re.sub('categorical_oh__Equipo_','',x) for x in col_names if 'categorical_oh__Equipo_' in x]
atmosferas = [re.sub('categorical_oh__Atmosfera_','',x) for x in col_names if 'categorical_oh__Atmosfera_' in x]
directs = [0,1]
mintime, maxtime = match_pd_big['POD_ETA'].min(),match_pd_big['POD_ETA'].max()
def create_data(product=None, region=None, equipo=None, atmosfera=None, direct=None, time=None) : 
    """
    create record with all values filled to predict on dataframe
    """
    assert product in products or product is None, f"Product must be one of {', '.join(products)}, not {product}"
    assert region in regions or region is None, f"Region must be one of {', '.join(regions)}"
    assert equipo in equipos or equipo is None, f"Equipo must be one of {', '.join(equipos)}"
    assert atmosfera in atmosferas or atmosfera is None, f"Atmosfera must be one of {', '.join(atmosferas)}"
    assert direct in directs, f"Direct must be 0 (transhipment) or 1 (direct)"
    assert mintime <= time <= maxtime
    data_dict = {'product':[product],'Region_POD':[region],'Equipo':[equipo],
                'Atmosfera':[atmosfera],'direct':[direct],'POD_ETA':[time]}
    return pd.DataFrame(data_dict)
def process_data(product=None, region=None, equipo=None, atmosfera=None, direct=None, time=None) :
    """
    apply preprocessor (only for NN model)
    """
    data = create_data(product, region, equipo, atmosfera, direct, time)
    return data, processor.transform(data)

# COMMAND ----------

sample0, sample1 = process_data('apple','Canada Este',"40'RF",'SIN AC',1,datetime(2021,1,10))
gbrt_model.predict(sample0), nn_model.predict(sample1)

# COMMAND ----------

# MAGIC %md # Fill in unknowns

# COMMAND ----------

# MAGIC %run "./xx_pricing_output_utils"

# COMMAND ----------

insight_output(['blueberry','pineapple','citrus'],['USA Costa Oeste','USA Costa Este','Europa'])

# COMMAND ----------

plots('grape','Europa')

# COMMAND ----------

plots('cherry',None)

# COMMAND ----------

plots('citrus',None)

# COMMAND ----------

plots('apple','USA Costa Este')

# COMMAND ----------

plots('apple','USA Costa Oeste')

# COMMAND ----------

plots('grape','USA Costa Este')

# COMMAND ----------

plots('grape','USA Costa Oeste')

# COMMAND ----------

plots('grape',None)

# COMMAND ----------

plots('pineapple','USA Costa Este')

# COMMAND ----------

plots('pineapple','USA Costa Oeste')

# COMMAND ----------

plots('pineapple',None)

# COMMAND ----------

importance = False 

if importance : 
    import mlflow.pyfunc
    from sklearn.inspection import permutation_importance
    gbrt_sk_model = mlflow.sklearn.load_model(gbrt_logged_model)
    importance = permutation_importance(gbrt_sk_model[-1], X_test, df_test['clm_line_counter_All_rate'],
                                        scoring='neg_mean_poisson_deviance',
                                        n_repeats=15,
                                        random_state=43929)
    meanimportances = importance.importances_mean
    colnames = processor.get_feature_names_out()
    stdimportances = importance.importances_std
    sorted(zip(colnames,meanimportances),key=lambda x:x[1],reverse=True)
    sorted_importances_idx = importance.importances_mean.argsort()
    importances = pd.DataFrame(
        importance.importances[sorted_importances_idx].T,
        columns=colnames[sorted_importances_idx],
    )
    fig,ax = plt.subplots(figsize=(20,15))
    importances.plot.box(vert=False, whis=10, ax=ax)
    ax.set_title("Permutation Importances (test set) gbrt")
    ax.axvline(x=0, color="k", linestyle="--")
    ax.set_xlabel("decrease in mean poisson deviance")
    #ax.figure.tight_layout()
    plt.show()
    fig,ax = plt.subplots(figsize=(12,8))
    top_importances = importances.iloc[:,-20:]
    top_importances.plot.box(vert=False, whis=10, ax=ax)
    ax.set_title("Permutation Importances (test set) gbrt")
    ax.axvline(x=0, color="k", linestyle="--")
    ax.set_xlabel("decrease in mean poisson deviance")
    #ax.figure.tight_layout()
    plt.show()
    
    nn_keras_model = mlflow.keras.load_model(nn_logged_model)
    nnimportance = permutation_importance(nn_keras_model, X_test, df_test['clm_line_counter_All_rate'],
                                        scoring='neg_mean_poisson_deviance',
                                        n_repeats=15,
                                        random_state=43929)
    sorted_importances_idx = nnimportance.importances_mean.argsort()
    nnimportances = pd.DataFrame(
        nnimportance.importances[sorted_importances_idx].T,
        columns=colnames[sorted_importances_idx],
    )
    fig,ax = plt.subplots(figsize=(20,15))
    nnimportances.plot.box(vert=False, whis=10, ax=ax)
    ax.set_title("Permutation Importances (test set) neural network")
    ax.axvline(x=0, color="k", linestyle="--")
    ax.set_xlabel("decrease in mean poisson deviance")
    #ax.figure.tight_layout()
    plt.show()

# COMMAND ----------

# MAGIC %md # Model Demo 1 - Data & Insights Output
# MAGIC 
# MAGIC This first example shows how the tree fruit model can be used to deliver quick insights to underwriters for Chile/Peru fruit exporters. 
# MAGIC 
# MAGIC *Inputs*
# MAGIC - A fruit product (or list of fruit products) & destination (or list of destinations) 
# MAGIC 
# MAGIC *Outputs*
# MAGIC - A range of estimates of loss rate per shipment by product
# MAGIC - Loss rate is based on all *opened* claims, regardless of cause or if it was paid/rejected
# MAGIC   - Plan design agnostic
# MAGIC 
# MAGIC ![image](https://user-images.githubusercontent.com/69253025/192392583-b024bb37-36a6-4bf9-9f4d-9046f0f98f60.png)

# COMMAND ----------

# MAGIC %md 
# MAGIC 
# MAGIC ### Example 1
# MAGIC 
# MAGIC A fruit producer that sends blueberries, pineapples, & citrus to the US & Europe

# COMMAND ----------

insight_output(['blueberry','pineapple','citrus'],['USA Costa Oeste','USA Costa Este','Europa'])

# COMMAND ----------

# MAGIC %md 
# MAGIC ### Example 2
# MAGIC A fruit producer that sends cherries to unknown destinations

# COMMAND ----------

insight_output('cherry',None)

# COMMAND ----------

# MAGIC %md 
# MAGIC ### Example 3
# MAGIC 
# MAGIC A fruit producer that sends Grapes to a variety of locations

# COMMAND ----------

insight_output(['grape'],['USA Costa Oeste','USA Costa Este','Europa','Rusia','Canada Oeste','India'])

# COMMAND ----------

insight_output('kiwifruit',None)

# COMMAND ----------

# MAGIC %md 
# MAGIC # Model Demo 2 - Claims Cost estimation & Premium development
# MAGIC 
# MAGIC In this example, the UW can input a goods & destinations & get the 90% confidence interval for premium needed. The confidence intervals assume total loss when there is a claim, so they can be seen as an upper bound to real premium. The estimates may have wide ranges and could be greatly improved from the simple set of assumptions used here.
# MAGIC 
# MAGIC Potential iterations & Improvements include : 
# MAGIC  - Allowing non-static losses & estimating distribution of losses
# MAGIC    - include deductible for realistic pricing
# MAGIC  - Breakdown by container/shipment 
# MAGIC  - Realistic partial loss

# COMMAND ----------

# MAGIC %md 
# MAGIC ### Example 1
# MAGIC 
# MAGIC A shipper sending blueberries & pineapple to the East Coast of USA and Europe

# COMMAND ----------

pricing_input(['blueberry','pineapple'],['USA Costa Este','Europa'], 1e5,1e6, 0.7)

# COMMAND ----------

# MAGIC %md 
# MAGIC ### Example 2 
# MAGIC A producer sending cherries to Asia

# COMMAND ----------

pricing_input(['cherry'],['Asia'], 9*1e5,9*1e6, 0.7)

# COMMAND ----------

# MAGIC %md 
# MAGIC ### Example 3
# MAGIC 
# MAGIC A grape producer shipping to the mediteranian

# COMMAND ----------

pricing_input(['grape'],['Mediterraneo'],89050,748910,0.7)
