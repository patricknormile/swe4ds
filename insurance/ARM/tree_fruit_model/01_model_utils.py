# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

# MAGIC %md #Packages

# COMMAND ----------

import statsmodels.api as sm
import statsmodels.formula.api as smf
from itertools import product
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score,roc_auc_score,log_loss,precision_score,recall_score,\
f1_score,balanced_accuracy_score,mean_absolute_error,mean_poisson_deviance,mean_tweedie_deviance,mean_squared_error
from sklearn.ensemble import HistGradientBoostingRegressor

# COMMAND ----------

# MAGIC %md #Data

# COMMAND ----------

model_use = 'average_proba'

match_df = spark.read.format('delta').table('prod_bronze.arm_match_df_consolidated')
clms_in = spark.read.format('delta').table('prod_bronze.arm_claims_complete_cleaned')
ship_in = spark.read.format('delta').table('prod_bronze.arm_shipments_excel_source_cleaned')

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
                    'clm_paid','clm_recoup','clm_insurance_paid','clm_not_rej','clm_any',
                    'clm_line_counter_Pagado','clm_line_counter_Recupero','clm_line_counter_Judicial','clm_line_counter_Siniestro','clm_line_counter_All',
                    'claim_amount'])
            .toPandas()
           )
match_pd['clm_line_not_rej'] = match_pd['clm_line_counter_Pagado'] + match_pd['clm_line_counter_Recupero'] + match_pd['clm_line_counter_Judicial'] + match_pd['clm_line_counter_Siniestro']

region_dict = ship_in.select('Destino_final','Region_POD').dropDuplicates(['Destino_final']).toPandas().set_index('Destino_final').to_dict()['Region_POD']
match_pd['region'] = match_pd['Destino_final'].replace(region_dict).replace({'Novorossiysk':'Rusia','Brasil':'Costa Este Sud America'})
x = match_pd['product'].value_counts(normalize=True)
product_replace = dict(zip(x.index,np.where(x.cumsum()<0.9,x.index,'other')))
v = match_pd['POD_ETA'].astype(int)
match_pd['time'] = (v - v.min()) / (v.max() - v.min())
match_pd['product_new'] = match_pd['product'].replace(product_replace)

# COMMAND ----------

# MAGIC %md #Functions

# COMMAND ----------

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

def preprocess_data(prod_i, reg_j, emb, time, match_pd=match_pd, endog_column='clm_line_not_rej', random_state=8419) : 
    """
    make dataframe & train/test split
    """
    assert (prod_i in range(1,17)) | (prod_i == False) | (prod_i is None), 'invalid prod_i'
    assert (reg_j in range(1,17)) | (reg_j == False) | (reg_j is None), 'invalid reg_j'
    assert (isinstance(emb, bool)) | (emb is None), 'invalid emb'
    assert (isinstance(time, bool)) | (time is None), 'invalid time'
    
    prod_i_val = prod_i if (prod_i in range(1,17)) else 16
    reg_j_val = reg_j if (reg_j in range(1,17)) else 16
    emb_ind, time_ind = emb if (emb is not None) else False, time if (time is not None) else False
    data_endog = match_pd[endog_column]
    data_exog_list = []
    dums_prod, dums_reg = top_cat_feats(prod_i_val, reg_j_val)
    if prod_i in range(1,17) : 
        data_exog_list.append(dums_prod)
    if reg_j in range(1,17) : 
        data_exog_list.append(dums_reg)
    if emb_ind : 
        data_exog_list.append(match_pd['Emb'])
    if time_ind : 
        data_exog_list.append(match_pd['time'])
    try : 
        data_exog = pd.concat(data_exog_list, axis=1)
    except ValueError : 
        data_exog = np.ones(len(data_endog))
    data_exp = match_pd['Emb']    
    # split
    X_train, X_test, y_train, y_test, exp_train, exp_test = train_test_split(data_exog,
                                                                             data_endog,
                                                                             data_exp,
                                                                             test_size=0.3,
                                                                             random_state=random_state)
    return X_train, X_test, y_train, y_test, exp_train, exp_test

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
        
#        self.prod_i = prod_i if (prod_i in range(1,17)) else 16
#        self.reg_j = reg_j if (reg_j in range(1,17)) else 16
#        self.emb_ind, self.time_ind = emb if (emb is not None) else False, time if (time is not None) else False
        self.family = family
        
        #endog 
        self.data_endog = match_pd[endog_column]
        # build exog table
        self.X_train, self.X_test, self.y_train, self.y_test = preprocess_data(prod_i,reg_j,emb,time,match_pd,endog_column,random_state)

        
        self.model = sm.GLM(self.y_train, self.X_train, family=self.family).fit()
        
        
    
    
    def summary(self) : 
        return self.model.summary()
    
    def score(self) : 
        y_pred = self.model.predict(self.X_test)
        mpd = mean_poisson_deviance(self.y_test, y_pred)
        mae = mean_absolute_error(self.y_test, y_pred)
        mse = mean_squared_error(self.y_test, y_pred)
        return mpd, mae, mse
    
    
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
