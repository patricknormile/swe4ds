# Databricks notebook source
# MAGIC %run "../arm_config"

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
df_train, df_test = train_test_split(match_pd_big, test_size=0.3, random_state=98727) # save tables & reload them 
X_train = processor.fit_transform(df_train)
X_test = processor.transform(df_test)
col_names = processor.get_feature_names_out()
products = [re.sub('categorical_oh__product_','',x) for x in col_names if 'categorical_oh__product_' in x]
regions = [re.sub('categorical_oh__Region_POD_','',x) for x in col_names if 'categorical_oh__Region_POD_' in x]
equipos = [re.sub('categorical_oh__Equipo_','',x) for x in col_names if 'categorical_oh__Equipo_' in x]
atmosferas = [re.sub('categorical_oh__Atmosfera_','',x) for x in col_names if 'categorical_oh__Atmosfera_' in x]
directs = [0,1]

# COMMAND ----------

match_pd_big

# COMMAND ----------

# MAGIC %md # Blueberries
# MAGIC 
# MAGIC In fact, if the blueberries kept under N.A. produced on the related pallet unit waste in the range of 6%–10%, the introduction of the MAP contributed significantly to containing these losses under 1.5%. The considerable drop in waste is related to the fact that the CO2 used, which, besides slowing down the respiratory metabolism of the fruit, can control the proliferation of the bacterial flora during post-harvesting since it has bacteriostatic and disenfectant action.
# MAGIC 
# MAGIC <a href="https://com-mendeley-prod-publicsharing-pdfstore.s3.eu-west-1.amazonaws.com/3ecc-CC-BY-2/10.3390/su9020261.pdf?X-Amz-Security-Token=IQoJb3JpZ2luX2VjEOr%2F%2F%2F%2F%2F%2F%2F%2F%2F%2FwEaCWV1LXdlc3QtMSJIMEYCIQDdXYUca%2BOCd9hWzEljMxtSFiZ00%2B7n0on%2Feg9lw9nyFwIhALTxZzw2AAnINok7yvTMJa%2FfX14tiRyg%2B%2B6ygo0u2LPgKowECJP%2F%2F%2F%2F%2F%2F%2F%2F%2F%2FwEQBBoMMTA4MTY2MTk0NTA1Igw%2B%2BitXhBN8RJpoo3sq4APlZVq5wOuRWpI8r5lNKEI4DDWA3BdpDh8zN82EpzVQ%2BxZZj0DLOZ2C4lLrDtWaQASUnsuErLwoxWQLmpWd8c7eSPCUpRTfifkRWlkveW%2Bjx8yXaBgyPZSP7KFvo1USmz098p4vIzOBEVbCcGBvo603bUJYbNvlylaUfRViA4Gp3keGKod0PjZyLubWsg%2FxTNNEU2v6t8ccaDYTJ5%2BlWNuFrwID9V9U%2F099V6cnuPx%2FRyiyXuU0L4sAxP5%2Fb2pV9UN8bieKCfG0rrAhs%2Fw7%2B4N%2B4V4sgV%2FLlUSlegHBbRvwO2T84uER2lF79nZc94eujA145Jc0IPP4yA3%2Bu9hbPc9Cdd3eKpP7Zs3dQqRlz%2BJCqb82T9alRif310FDKeITW1icNmzTNeqEf5R0PqdGeOHj8GcoBZJEREAGQ2HYEQxbv31OhLEqfQgWJbZBsOWbLIHM%2F75edD7uVhJl%2BPZe9lMLdqXMXRx90ZpqxAINEZD418DO3c98JYOgUlctaXoLfDnnxjeWpMOzNQpRXCXPag9CUOZRdJC6k9JImfq83GXupDF7DXWTf%2Ftv4yWcoIqZB8Tz5J7QyaUBS6F1BqRpytyClyCprS07YYv1jf4jT3G0b9YNUm1h7v1j60oocZeCdq0w0caymQY6pAEfuaC5x055%2BAQOeVatSPxufYVQHPaihtlbgA5jdZb%2B7J39sPkA59eV%2FK%2FmaOWn7J%2FIIeyCAYGhBiAkfZg9Re3mD%2B47C%2B6fGX7m9VlqVVwb0ykaj%2Bekoskidn3zxsMVtFncrhSFO7EwTboFoHf44gt2vIdaoBDuCsx0B1LBn6LQAH1SxQZIsMa4vO4Csf%2FoApHr%2FjpScTA11ri8V4X%2FtaDtCCsrFg%3D%3D&X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Date=20220922T194548Z&X-Amz-SignedHeaders=host&X-Amz-Expires=300&X-Amz-Credential=ASIARSLZVEVE3E3A44PV%2F20220922%2Feu-west-1%2Fs3%2Faws4_request&X-Amz-Signature=65b87d62084130bffcd4ea1d65174860a5d0cce3dccc20d8a8ff5afc96c76501">source</a>

# COMMAND ----------

df=match_pd_big[match_pd_big['product']=='blueberry']
df['clm_line_counter_All_rate'].sum()/df['Emb_line'].sum(),df['clm_line_counter_All_rate'].mean()
# in the correct ballpark

# COMMAND ----------

prods = match_pd_big['product'].value_counts()
df=match_pd_big.copy()
print('all','',df['clm_line_counter_All_rate'].sum()/df['Emb_line'].sum(),df['clm_line_counter_All_rate'].mean())
for p in prods.index : 
    df=match_pd_big[match_pd_big['product']==p]
    print(p,prods.loc[p],df['clm_line_counter_All_rate'].sum()/df['Emb_line'].sum(),df['clm_line_counter_All_rate'].mean())

# COMMAND ----------

# MAGIC %md # Pineapple
# MAGIC 
# MAGIC 83% no damage, 5% underripe with small sample size
# MAGIC 
# MAGIC <a href="https://vdocuments.mx/comparison-of-reusable-and-single-use-plastic-and-paper-shipping-containers.html?page=5">source</a>

# COMMAND ----------

# MAGIC %md # Citrus
# MAGIC 
# MAGIC hard to find good sources

# COMMAND ----------

# MAGIC %md # Credibility
# MAGIC 
# MAGIC Pretty close to full credibility on entire dataset (89% within 10%)

# COMMAND ----------

df=match_pd_big.copy()
(df['clm_line_counter_All_rate']*df['Emb_line']).sum()/df['Emb_line'].sum(),df['clm_line_counter_All_rate'].mean()

# COMMAND ----------

empirical_mean = df['clm_line_counter_All_rate'].mean()
size = len(df['clm_line_counter_All_rate'])
n = 1000
sample_means = np.zeros(n)
for i in range(n) : 
    sample_means[i] = np.mean(df['clm_line_counter_All_rate'].sample(size, replace=True))
np.percentile(sample_means, [5, 95]), (empirical_mean *0.9, empirical_mean*1.1)

# COMMAND ----------

np.sum((sample_means >= empirical_mean *0.9) & (sample_means <= empirical_mean*1.1))/float(n)

# COMMAND ----------


