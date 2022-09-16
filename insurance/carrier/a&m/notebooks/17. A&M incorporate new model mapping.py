# Databricks notebook source
# MAGIC %run "./A&M Config"

# COMMAND ----------

pat_df_raw = spark.read.parquet(base_dbfs_path[5:] + '/carrier_pat_df_updt_may23').toPandas()

# COMMAND ----------

model_mapping = sqlContext.sql(
    '''
    select *
    from prod_bronze.carrier_model_info
    '''
).toPandas()

# COMMAND ----------

pat_df_raw = pat_df_raw.rename(columns={'index':'TRUSerial'})

# COMMAND ----------

model_mapping = model_mapping.rename(columns={'index':'TRUSerial'})

# COMMAND ----------

def map_model(TRUSerial):
    return model_mapping[model_mapping.TRUSerial == TRUSerial].model.values[0]

pat_df_raw['model'] = pat_df_raw.TRUSerial.apply(map_model)

# COMMAND ----------

pat_df_raw.model.value_counts()

# COMMAND ----------

# MAGIC %md #Redo Patrick's cleaning

# COMMAND ----------

pat_df = pat_df_raw[pat_df_raw['seg_type']!= 'uk']
pat_df['ship_flag'] = np.where(pat_df['seg_type']=='sh', 1, 0)
pat_df = pat_df[(pat_df['length_hours'] >= 4) & (pat_df['length_hours'] < 100*24)]


# COMMAND ----------

gdf1 = gpd.GeoDataFrame(geometry=gpd.points_from_xy(pat_df['last_Longitude'], pat_df['last_Latitude']),
                               crs="EPSG:4326").to_crs("EPSG:2163")
gdf0 = gpd.GeoDataFrame(geometry=gpd.points_from_xy(pat_df['first_Longitude'], pat_df['first_Latitude']),
                               crs="EPSG:4326").to_crs("EPSG:2163")
dist = gdf1.distance(gdf0)
pat_df['net_distance'] = dist

# COMMAND ----------

model_counts = pat_df.model.value_counts()
n_models = (model_counts.values > 100).sum()
model_cond_list = [pat_df.model == x for x in model_counts.index[:n_models]]
model_choice_list = [x for x in model_counts.index[:n_models]]
pat_df['model_clean'] = np.select(model_cond_list, model_choice_list,'other')

# COMMAND ----------

pat_df['model_clean'].value_counts()

# COMMAND ----------

pat_df.model.value_counts()

# COMMAND ----------

pat_df.ShutDownAlarm.mean()

# COMMAND ----------

#arbitrary cut off - to redo when vic gets us right number
# pat_df = pat_df[pat_df.start_SwitchOnHours < 10000]
pat_df = pat_df[
    ((pat_df.model == 'Vector 8600MT') & (pat_df.start_SwitchOnHours <= 14889)) |
    ((pat_df.model == 'Vector 8500') & (pat_df.start_SwitchOnHours <= 13131)) |
    ((pat_df.model == 'X4 7300') & (pat_df.start_SwitchOnHours <= 10992)) |
    ((pat_df.model == 'X4 7500') & (pat_df.start_SwitchOnHours <= 11452)) |
    ((pat_df.model == 'Vector 8100') & (pat_df.start_SwitchOnHours <= 15135))
]

# COMMAND ----------

# pat_df.MechTempAlarm.mean()
pat_df.ShutDownAlarm.mean()

# COMMAND ----------

ntile_col = lambda col, n : pd.qcut(col, n, ['q'+str(i) for i in range(1,n+1)])
pat_df['length_quartile'] = ntile_col(pat_df['length_hours'], 4)
pat_df['length_decile'] = ntile_col(pat_df['length_hours'], 10)

# COMMAND ----------

#interestingly, this removes all the 'other' and rarer model types
pat_df.model_clean.value_counts()

# COMMAND ----------

pat_df.shape

# COMMAND ----------

# MAGIC %md #Rerun model analysis

# COMMAND ----------

from sklearn.linear_model import LogisticRegression

from sklearn.model_selection import train_test_split,KFold,cross_val_score
from sklearn.multiclass import OneVsRestClassifier
from sklearn.preprocessing import MinMaxScaler, StandardScaler, PolynomialFeatures, FunctionTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import log_loss, f1_score, precision_score, recall_score, accuracy_score, roc_auc_score
from sklearn.feature_selection import SelectKBest, mutual_info_classif

gf, sf = ['model_clean'], ['MechTempAlarm','LeadMechAlarm', 'NotLeadMechAlarm', 'ShutDownAlarm', 'TempAlarm'] 
features_to_use = ['model_clean','length_hours','start_SwitchOnHours']
features_to_use_ctrl = ['model_clean','start_SwitchOnHours_quartile','length_quartile']
y_variables = sf

# COMMAND ----------

model_dummies = pd.get_dummies(pat_df['model_clean'])
sw_hours_feat = np.where(pat_df['start_SwitchOnHours']==0,
                         0.,
                         pat_df['start_SwitchOnHours_quartile'].replace({'q1':0.25,'q2':0.5,'q3':0.75,'q4':1.})
                        )
#seg_type_ctrl = pd.get_dummies(pat_df['seg_type']).iloc[:,0]
length_ctrl_dummies = pd.get_dummies(pat_df['length_quartile'], prefix='length')

# COMMAND ----------

X_0 = pd.concat(
    [
        model_dummies,
        pat_df['start_SwitchOnHours'],
        #pd.Series(seg_type_ctrl, name='shipping'),
        length_ctrl_dummies
    ],
    axis=1
)

# COMMAND ----------

X_0_train, X_0_test, y_mechtemp_train, y_mechtemp_test, y_leading_train, y_leading_test, y_notlead_train, y_notlead_test, y_sd_train, y_sd_test, y_temp_train, y_temp_test = train_test_split(
    X_0, *(pat_df[x].values for x in y_variables),
    test_size=0.2,
    random_state=990,
)
mm_scl = MinMaxScaler()
X_0_train_scl = mm_scl.fit_transform(X_0_train)
X_0_test_scl = mm_scl.transform(X_0_test)
X_0_train_scl.min(), X_0_train_scl.max(), X_0_test_scl.min(), X_0_test_scl.max()
train_y = [y_mechtemp_train,y_leading_train,y_notlead_train,y_sd_train,y_temp_train]
test_y = [y_mechtemp_test,y_leading_test,y_notlead_test,y_sd_test,y_temp_test]

# COMMAND ----------

cv = KFold(n_splits=4, random_state=1, shuffle=True)
def cv_output(X, ys:list, ynames:list) :
    assert len(ys) == len(ynames) 
    for i, y in enumerate(ys) : 
        print(f"*************** Scores for {ynames[i]} ***************", "\n")
        for C in [.0001,.001,.01,.1,.25,1,10,100,500,1000]:
            model = LogisticRegression(penalty='l2',C=C, class_weight='balanced')
            #scores = cross_val_score(model, X_train_scale, y_train, scoring='roc_auc', cv=cv, n_jobs=-1)
            scores = cross_val_score(model, X, y, scoring='neg_log_loss', cv=cv, n_jobs=-1)
            print(C)
            print('mean neg log loss:',np.mean(scores)) #auc not same as log loss is my understanding
        print("\n"*4)
            
cv_output(X_0_train_scl, train_y, y_variables)

# COMMAND ----------

y_vecs_dict = dict(zip(y_variables, train_y))
y_vecs_test_dict = dict(zip(y_variables, test_y))
lr_0_ests = dict(zip(y_variables,[LogisticRegression(penalty='l2',C=500, class_weight='balanced') for x in range(len(y_variables))]))
def fit_score_model(model, X_train, X_test, y_train, y_test) : 
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    probas = model.predict_proba(X_test)[:,1]
    print(f"Class Positive percent: {round(y_train.mean()*100,2)}%")
    print(f"Accuracy: {accuracy_score(y_test,preds)}")
    print(f"Recall: {recall_score(y_test,preds)}")
    print(f"Precision: {precision_score(y_test,preds)}")
    print(f"F1 score: {f1_score(y_test,preds)}")
    print(f"ROC AUC: {roc_auc_score(y_test, probas)}")
    print(f"LogLoss: {log_loss(y_test, probas)}")
    return model
for k,v in lr_0_ests.items() :
    print(f"********************* {k} *********************")
    v = fit_score_model(v, X_0_train_scl, X_0_test_scl, y_vecs_dict[k], y_vecs_test_dict[k])
    lr_0_ests[k] = v
    print("\n\n")

# COMMAND ----------

print("ODDS RATIO")
for k in lr_0_ests : 
    print(k)
    coef_dict = dict(zip([*X_0_train.columns],lr_0_ests[k].coef_.ravel()))
    for k,v in coef_dict.items() : 
        print("\t",k,":",np.exp(v))
    print("\n")

# COMMAND ----------

# MAGIC %md With interaction terms

# COMMAND ----------

model_cols = [*model_dummies.columns]
time_col = ['start_SwitchOnHours']
length_cols = [f'length_q{i}' for i in range(1,5)]
cols_want = ['1'] + \
    model_cols + \
    time_col + \
    length_cols + \
    [' '.join([x, y]) for x in model_cols for y in time_col] + \
    [' '.join([x, y]) for x in time_col for y in length_cols] + \
    [' '.join([x, y]) for x in model_cols for y in length_cols]

# COMMAND ----------

pf = PolynomialFeatures(degree=2,interaction_only=True)
#selector = SelectKBest(score_func = mutual_info_classif, k = 20)
pf.fit(X_0_train)
X_0_train_poly = pf.transform(X_0_train)
X_cols_in = [*X_0.columns]
poly_feature_names = pf.get_feature_names(X_cols_in)

scaler_0 = MinMaxScaler()

def selector_function(X) :
    df = pd.DataFrame(X, columns=poly_feature_names) 
    df = df[cols_want]
    return df

selector = FunctionTransformer(selector_function)

pipeline_steps_0 = []

# add polynomial features
pipeline_steps_0.append(('polynomial_features', pf))

# add selector
pipeline_steps_0.append(('feature_selector', selector))

# add scaler
pipeline_steps_0.append(('scaler', scaler_0))

preprocess_pipe = Pipeline(steps = pipeline_steps_0)

X_0_train_process = preprocess_pipe.fit_transform(X_0_train)

# COMMAND ----------

X_0_test_process = preprocess_pipe.transform(X_0_test)

# COMMAND ----------

lr_int_ests = dict(zip(y_variables,[LogisticRegression(penalty='l2',C=500, class_weight='balanced') for x in range(len(y_variables))]))

for k,v in lr_int_ests.items() :
    print(f"********************* {k} *********************")
    v = fit_score_model(v, X_0_train_process, X_0_test_process, y_vecs_dict[k], y_vecs_test_dict[k])
    lr_int_ests[k] = v
    print("\n\n")

# COMMAND ----------

print("ODDS RATIO")
for k in lr_int_ests : 
    print(k)
    coef_dict = dict(zip(cols_want,lr_int_ests[k].coef_.ravel()))
    for k,v in coef_dict.items() : 
        print("\t",k,":",np.exp(v))
    print("\n")

# COMMAND ----------

# MAGIC %md Model with binned mech age variables

# COMMAND ----------

X_1 = pd.concat(
    [
        model_dummies.reset_index(drop=True),
        pd.Series(sw_hours_feat,name='start_mech_age_quartile'),
        #pd.Series(seg_type_ctrl, name='shipping'),
        length_ctrl_dummies.reset_index(drop=True)
    ],
    axis=1
)

# COMMAND ----------

X_1_train, X_1_test, y_mechtemp_train, y_mechtemp_test, y_leading_train, y_leading_test, y_notlead_train, y_notlead_test, y_sd_train, y_sd_test, y_temp_train, y_temp_test = train_test_split(
    X_1, *(pat_df[x].values for x in y_variables),
    test_size=0.2,
    random_state=990,
)
train_y = [y_mechtemp_train,y_leading_train,y_notlead_train,y_sd_train,y_temp_train]
test_y = [y_mechtemp_test,y_leading_test,y_notlead_test,y_sd_test,y_temp_test]
X_1_train.values.min(), X_1_train.values.max(), X_1_test.values.min(), X_1_test.values.max()

# COMMAND ----------

cv_output(X_1_train, train_y, y_variables)

# COMMAND ----------

y_vecs_dict = dict(zip(y_variables, train_y))
y_vecs_test_dict = dict(zip(y_variables, test_y))
lr_1_ests = dict(zip(y_variables,[LogisticRegression(penalty='l2',C=500, class_weight='balanced') for x in range(len(y_variables))]))
for k,v in lr_1_ests.items() :
    print(f"********************* {k} *********************")
    v = fit_score_model(v, X_1_train, X_1_test, y_vecs_dict[k], y_vecs_test_dict[k])
    lr_1_ests[k] = v
    print("\n\n")

# COMMAND ----------

print("ODDS RATIO")
for k in lr_1_ests : 
    print(k)
    coef_dict = dict(zip([*X_1_train.columns],lr_1_ests[k].coef_.ravel()))
    for k,v in coef_dict.items() : 
        print("\t",k,":",np.exp(v))
    print("\n")

# COMMAND ----------

from skopt import BayesSearchCV
from skopt.space import Real, Integer, Categorical
from xgboost import XGBClassifier
from sklearn.metrics import make_scorer

def get_tuned_clf(classifier, search_space, cv, scorer, X_train, y_train) : 
    bayes_search = BayesSearchCV(
        estimator=classifier,
        search_spaces=search_space,
        n_jobs=-1,
        cv=cv,
        scoring=scorer,
        verbose=1,
        random_state=291,
        n_iter=50
    )
    bayes_search.fit(X_train,y_train)
    return bayes_search
scorer = make_scorer(log_loss)

# COMMAND ----------

def sample_weight_array(y_train) :
    sample_weight = len(y_train) / (len(np.unique(y_train)) * np.bincount(y_train))
    weight_array = np.ones(len(y_train), dtype='float')
    for i, x in enumerate(y_train) : 
        weight_array[i] = sample_weight[x]
    return weight_array

def create_xgb(X_train, y_train) :
    cnts = np.bincount(y_train)
    weight_array = sample_weight_array(y_train)
    xgb = XGBClassifier(
        objective='binary:logistic',
        seed=78,
        n_jobs=-1,
        sample_weight=weight_array,
        scale_pos_weight = cnts[0] / cnts[1],
        eval_metric='logloss'
    )
    XGBOOST_CLASSIFICATION_SEARCH_SPACES = {
        'learning_rate': Real(0.01, 1, prior='log-uniform'),
        'eta': Real(0.005, 1),
        'min_child_weight': Integer(1, 8),
        'n_estimators': Integer(50, 1500),
        'max_depth': Integer(1, 15),
        'subsample': Real(0.1, 1),
        'colsample': Real(0.5, 1),
        'colsample_bynode': Real(0.5, 1),
        'colsample_bylevel': Real(1e-6, 1),
        'gamma': Real(0, 0.5),
        'alpha': Real(0.01, 10, prior='log-uniform'),
        'lambda': Real(0.01, 10, prior='log-uniform'),
        'colsample_bytree': Real(1e-6, 1),
        'importance_type': Categorical(['gain', 'weight', 'cover', 'total_gain', 'total_cover'])
    }    
    cv = KFold(n_splits=3, random_state=1, shuffle=True)
    xgb_bayes_search = get_tuned_clf(
        xgb,
        XGBOOST_CLASSIFICATION_SEARCH_SPACES,
        cv,
        scorer,
        X_train,
        y_train
    )
    return xgb_bayes_search

def create_xgb_params(X_train, y_train, **kwargs) :
    params = kwargs
    params['sample_weight'] = sample_weight_array(y_train)
    xgb = XGBClassifier(**params)
    xgb.fit(X_train, y_train)
    return xgb

# COMMAND ----------

pat_df.model.value_counts()

# COMMAND ----------

pat_df.groupby('length_decile').MechTempAlarm.mean()

# COMMAND ----------

pat_df[pat_df.length_decile == 'q1'].length_hours.describe()

# COMMAND ----------

pat_df[pat_df.length_hours <= 5.1].MechTempAlarm.mean()

# COMMAND ----------

pat_df[pat_df.length_decile == 'q1'].groupby('model').MechTempAlarm.mean()

# COMMAND ----------

pat_df[(pat_df.model == 'Vector 8500') & (pat_df.length_hours < 6)].MechTempAlarm.mean()

# COMMAND ----------

X_0_train, X_0_test, y_mechtemp_train, y_mechtemp_test, y_leading_train, y_leading_test, y_notlead_train, y_notlead_test, y_sd_train, y_sd_test, y_temp_train, y_temp_test = train_test_split(
    X_0, *(pat_df[x].values for x in y_variables),
    test_size=0.2,
    random_state=990,
)
mm_scl = MinMaxScaler()
X_0_train_scl = mm_scl.fit_transform(X_0_train)
X_0_test_scl = mm_scl.transform(X_0_test)

train_y = [y_mechtemp_train,y_leading_train,y_notlead_train,y_sd_train,y_temp_train]
test_y = [y_mechtemp_test,y_leading_test,y_notlead_test,y_sd_test,y_temp_test]

# COMMAND ----------

xgb_mt_param_set = {'objective': 'binary:logistic',
 'use_label_encoder': False,
 'base_score': 0.5,
 'booster': 'gbtree',
 'callbacks': None,
 'colsample_bylevel': 1.0,
 'colsample_bynode': 1.0,
 'colsample_bytree': 1e-06,
 'early_stopping_rounds': None,
 'enable_categorical': False,
 'eval_metric': 'logloss',
 'gamma': 0.0,
 'gpu_id': -1,
 'grow_policy': 'depthwise',
 'importance_type': 'cover',
 'interaction_constraints': '',
 'learning_rate': 0.01,
 'max_bin': 256,
 'max_cat_to_onehot': 4,
 'max_delta_step': 0,
 'max_depth': 1,
 'max_leaves': 0,
 'min_child_weight': 1,
 'missing': np.nan,
 'monotone_constraints': '()',
 'n_estimators': 1348,
 'n_jobs': -1,
 'num_parallel_tree': 1,
 'predictor': 'auto',
 'random_state': 78,
 'reg_alpha': 0.061979983,
 'reg_lambda': 0.0219728053,
 'sampling_method': 'uniform',
 'scale_pos_weight': 32.2896174863388,
 'subsample': 0.9438967744884176,
 'tree_method': 'exact',
 'validate_parameters': 1,
 'verbosity': None,
 'seed': 78,
 'alpha': 0.0619799825802746,
 'colsample': 1.0,
 'eta': 0.02691981119391711,
 'lambda': 0.021972805412293777}

xgb_mt = create_xgb_params(X_0_train_scl, y_mechtemp_train, **xgb_mt_param_set)
xgb_sd = create_xgb_params(X_0_train_scl, y_sd_train, **xgb_mt_param_set)

# COMMAND ----------

def score_model(fittedmodel, X_test, y_test) : 
    
    preds = fittedmodel.predict(X_test)
    probas = fittedmodel.predict_proba(X_test)[:,1]
    print(f"Class Positive percent: {round(y_test.mean()*100,2)}%")
    print(f"Accuracy: {accuracy_score(y_test,preds)}")
    print(f"Recall: {recall_score(y_test,preds)}")
    print(f"Precision: {precision_score(y_test,preds)}")
    print(f"F1 score: {f1_score(y_test,preds)}")
    print(f"ROC AUC: {roc_auc_score(y_test, probas)}")
    print(f"LogLoss: {log_loss(y_test, probas)}")
    print('\n'*2)
score_model(xgb_mt, X_0_test_scl, y_mechtemp_test)
score_model(xgb_sd, X_0_test_scl, y_sd_test)

# COMMAND ----------

#xgb_mt_pol2 = create_xgb_params(X_0_train_process, y_mt_train, **params)
xgb_mt_pol2 = create_xgb_params(X_0_train_process, y_mechtemp_train, **xgb_mt_param_set)
xgb_sd_pol2 = create_xgb_params(X_0_train_process, y_sd_train, **xgb_mt_param_set)

# COMMAND ----------

log_loss(y_mechtemp_test,xgb_mt_pol2.predict_proba(X_0_test_process)[:,1],eps=0.0000001), log_loss(y_sd_test,xgb_sd_pol2.predict_proba(X_0_test_process)[:,1],eps=0.0000001)

# COMMAND ----------

score_model(xgb_mt_pol2, X_0_test_process, y_mechtemp_test)
score_model(xgb_sd_pol2, X_0_test_process, y_sd_test)

# COMMAND ----------

# MAGIC %md # Pricing Matrix
# MAGIC Take in features (include distribution of continuous features) and spit out probability from different models

# COMMAND ----------

from itertools import product

in_cols = X_0.columns
model_identity_matrix = np.identity(len([*model_dummies.columns]), dtype='int')
model_feat_dict = {x : model_identity_matrix[i] for i,x in enumerate(model_dummies.columns)}
time_sample = sorted(X_0['start_SwitchOnHours'].sample(50))
length_identity_matrix = np.identity(4, dtype='int')
length_feat_dict = {'length_q' + repr(i+1) : length_identity_matrix[i] for i in range(4)}

def _assemble_inputs_0(model_vals, time, length_vals) : 
    assert len(model_vals) == len(model_dummies.columns), 'model vals wrong length'
    assert sum(model_vals) == 1, 'please choose exactly one model'
    assert len(length_vals) == 4, 'length vals wrong length'
    assert sum(length_vals) == 1, 'please pick one & only one quartile'
    out = pd.DataFrame()
    row = np.array([*model_vals] + [time] + [*length_vals]).reshape((1, len(model_vals)+1+len(length_vals)))
    out = pd.DataFrame(row, columns=in_cols)
    return out

def create_dataframe_0() : 
    df = pd.DataFrame()
    for m, t, l in product(model_feat_dict.values(), time_sample, length_feat_dict.values()) : 
        df = pd.concat([df, _assemble_inputs_0(m,t,l)])
    return df
df_0 = create_dataframe_0()
df_0

# COMMAND ----------

scld_X_matrix = mm_scl.transform(df_0)
poly_X_matrix = preprocess_pipe.transform(df_0)

df_0['LogReg_proba'] = lr_0_ests['MechTempAlarm'].predict_proba(scld_X_matrix)[:,1]
df_0['XGB_proba'] = xgb_mt.predict_proba(scld_X_matrix)[:,1]

#interaction terms

df_0['LogRegInteract_proba'] = lr_int_ests['MechTempAlarm'].predict_proba(poly_X_matrix)[:,1]
df_0['XGBInteract_proba'] = xgb_mt_pol2.predict_proba(poly_X_matrix)[:,1]

df_0

# COMMAND ----------

def pricing_matrix_plot(matrix, model, proba_field) : 
    """
    matrix - pricing matrix
    model - one of fridge models
    proba field - one of the probability fields in pricing matrix
    """
    submatrix = matrix[matrix[model]==1]
    plt.figure()
    lgnd = ['length_q'+repr(i) for i in range(1,5)]
    for i, val in enumerate(lgnd) : 
        newsub = submatrix[submatrix[val] == 1]
        x = newsub['start_SwitchOnHours']
        y = newsub[proba_field]
        plt.plot(x,y)
    plt.legend(lgnd)
    plt.xlabel('Mechanical Age (hours)')
    plt.title(f"{model} failure probability by segment length ({proba_field})" )
    plt.show()
    

for x in model_dummies.columns : 
    pricing_matrix_plot(df_0, x, 'LogReg_proba')

# COMMAND ----------

for x in model_dummies.columns : 
    pricing_matrix_plot(df_0, x, 'XGB_proba')

# COMMAND ----------

# MAGIC %md #Model Calibration

# COMMAND ----------

from sklearn.calibration import calibration_curve

prob_true, proba_lr_means = calibration_curve(y_mechtemp_test, 
                                              lr_0_ests['MechTempAlarm'].predict_proba(X_0_test_scl)[:,1],
                                              n_bins=8,
                                              strategy='uniform'
                                             )

prob_true, proba_lr_means

plt.plot([0, 1], [0, 1], linestyle = '--', label = 'Perfect calibration')
plt.plot(proba_lr_means, prob_true)
plt.title('Logistic Regression Calibration')
plt.show()

# COMMAND ----------

prob_true, proba_xgb_means = calibration_curve(y_mechtemp_test, 
                                              xgb_mt.predict_proba(X_0_test_scl)[:,1],
                                              n_bins=8,
                                              strategy='uniform'
                                             )


plt.plot([0, 1], [0, 1], linestyle = '--', label = 'Perfect calibration')
plt.plot(proba_xgb_means, prob_true)
plt.title('XGBoost calibration')
plt.show()

# COMMAND ----------

# MAGIC %md #Save models

# COMMAND ----------

model_dir = "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_models"

# COMMAND ----------

def gbdf_func(df, gf, sf, aggs:list) : 
    gbdf = df[gf+sf].groupby(gf).agg(aggs)
    gbdf.columns = [x + '_' + y for y in sf for x in aggs]
    return gbdf

def gbdf_mean(df, gf, sf, aggs = ['mean','count']) :
    assert 'count' in aggs
    gbdf = gbdf_func(df, gf, sf, aggs)
    gbdf = gbdf[['mean_' + y for y in sf] + ['count_'+sf[0]]]
    gbdf.columns = ['mean_' + y for y in sf] + ['count']
    return gbdf

gbdf_mean(pat_df, ['model_clean'], ['MechTempAlarm']).reset_index().to_csv(model_dir + '/actual_rate_by_model_aug31.csv', index=False)

# COMMAND ----------

save_control = True
def save_model(model, model_type, path) : 
    assert model_type in ['xgboost','sklearn']
    if model_type == 'xgboost' : 
        mlflow.xgboost.save_model(model, path)
    else : 
        mlflow.sklearn.save_model(model, path)
date = 'sep13'
if save_control :
    save_model(lr_0_ests['MechTempAlarm'], 'sklearn', model_dir + "/logistic_regression_no_interaction_sep13")
    save_model(lr_int_ests['MechTempAlarm'], 'sklearn', model_dir + "/logistic_regression_with_interaction_sep13")
    save_model(xgb_mt, 'xgboost', model_dir + "/xgboost_no_interaction_sep13")
    save_model(xgb_mt_pol2, 'xgboost', model_dir + "/xgboost_with_interaction_sep13")
    save_model(lr_0_ests['ShutDownAlarm'], 'sklearn', model_dir + "/logistic_regression_no_interaction_severe_codes_sep13")
    save_model(lr_int_ests['ShutDownAlarm'], 'sklearn', model_dir + "/logistic_regression_with_interaction_severe_codes_asep13")
    save_model(xgb_sd, 'xgboost', model_dir + "/xgboost_no_interaction_severe_codes_sep13")
    save_model(xgb_sd_pol2, 'xgboost', model_dir + "/xgboost_with_interaction_severe_codes_sep13")

# COMMAND ----------

X_scl_all = np.concatenate([X_0_train_scl, X_0_test_scl])
# X_scl_all = np.concatenate([X_0_train_process, X_0_test_process])
X_scl_all.shape,X_0_train_scl.shape,X_0_test_scl.shape


X_all_df = pd.DataFrame(X_scl_all, columns=X_0.columns)
# X_all_df = pd.DataFrame(X_scl_all, columns=cols_want)

X_all_df['predicted_probability'] = xgb_mt.predict_proba(X_scl_all)[:,1]
# X_all_df['predicted_probability'] = xgb_mt_pol2.predict_proba(X_scl_all)[:,1]

X_all_df.mean()

# COMMAND ----------

gf,sf = [f'length_q{i}' for i in range(1,5)],['predicted_probability']
dfagg = lambda x : X_all_df[X_all_df[x]==1][gf+sf].groupby(gf).mean().reset_index()
dfextract = lambda df,flds : {y : df[df[y]==1]['predicted_probability'].values[0] for y in flds}

df_agged = pd.DataFrame().from_dict({x : dfextract(dfagg(x), gf) for x in model_dummies.columns}, orient='index')
gf, sf = [*model_dummies.columns], ['predicted_probability']
#df_agged = pd.DataFrame().from_dict({x : dfagg(x) for x in model_dummies.columns},)
df_total_agged = pd.DataFrame().from_dict({x : dfagg(x)['predicted_probability'].values for x in gf}, orient='index')
df_total_agged.columns = ['overall_predicted_prob']
df_relative = df_agged.merge(df_total_agged, left_index=True, right_index=True)

if save_control :
    df_relative.to_csv(model_dir + "/overall_pricing_sep13.csv", index=True)

# COMMAND ----------

df_relative

# COMMAND ----------

age_dist = {x : np.percentile(X_all_df[X_all_df[x]==1]['start_SwitchOnHours'], [0,25,50,75,100]) for x in model_dummies.columns}
age_dist

# COMMAND ----------

save_dict = {k : v * X_0_train['start_SwitchOnHours'].max() for k,v in age_dist.items()}
import pickle
with open(model_dir + '/age_dict_aug31.pickle', 'wb') as fl : 
    pickle.dump(save_dict, fl, protocol=pickle.HIGHEST_PROTOCOL)

# COMMAND ----------

age_lookup_idxs = dict(zip(('low', 'medlow', 'medhigh', 'high') , ([0,1], [1,2], [2,3], [3,4])))
age_lookup = lambda model, id0 : age_dist[model][id0]

out_matrix = pd.DataFrame()

for m_k, m_v in model_feat_dict.items() : 
    for a_k, a_v in age_lookup_idxs.items() : 
        for bound, idx in zip( ('lowerbound','upperbound'), a_v) : 
            age_input = age_lookup(m_k, idx)
            row_dict = {'model' : [m_k], 'age' : [a_k], 'bound' : [bound]}
            row_df = pd.DataFrame().from_dict(row_dict, orient='columns')
            for l_k, l_v in length_feat_dict.items() : 
                pred_row = _assemble_inputs_0(m_v, age_input, l_v)
                pred_proba = xgb_mt.predict_proba(pred_row)[:,1]
                row_df[f'{l_k}_prob'] = pred_proba
            out_matrix = pd.concat([out_matrix,row_df])
        #do average
        row_dict = {'model' : [m_k], 'age' : [a_k], 'bound' : 'average'}
        row_df = pd.DataFrame().from_dict(row_dict, orient='columns')
        for l_k, l_v in length_feat_dict.items() : 
            age_inputs = np.linspace(age_dist[m_k][a_v[0]],age_dist[m_k][a_v[1]],num=10)
            pred_probas = [xgb_mt.predict_proba(_assemble_inputs_0(m_v, age_input, l_v))[:,1] for age_input in age_inputs]
            pred_proba = np.mean(pred_probas)
            row_df[f'{l_k}_prob'] = pred_proba
        out_matrix = pd.concat([out_matrix,row_df])
out_matrix

# COMMAND ----------

# age_lookup_idxs = dict(zip(('low', 'medlow', 'medhigh', 'high') , ([0,1], [1,2], [2,3], [3,4])))
# age_lookup = lambda model, id0 : age_dist[model][id0]

# out_matrix = pd.DataFrame()

# for m_k, m_v in model_feat_dict.items() : 
#     for a_k, a_v in age_lookup_idxs.items() : 
#         for bound, idx in zip( ('lowerbound','upperbound'), a_v) : 
#             age_input = age_lookup(m_k, idx)
#             if age_input == 0:
#                 age_input = 0.01
#             row_dict = {'model' : [m_k], 'age' : [a_k], 'bound' : [bound]}
#             row_df = pd.DataFrame().from_dict(row_dict, orient='columns')
#             for l_k, l_v in length_feat_dict.items() : 
#                 pred_row = _assemble_inputs_0(m_v, age_input, l_v)
#                 pred_proba = xgb_mt.predict_proba(pred_row)[:,1]
#                 row_df[f'{l_k}_prob'] = pred_proba
#             out_matrix = pd.concat([out_matrix,row_df])
# out_matrix

# COMMAND ----------

out_matrix.to_csv(model_dir + '/pricing_matrix_xgb_sep13.csv', index=False)

# COMMAND ----------

pat_df = pat_df.drop(columns = '__index_level_0__')
pat_df.to_parquet('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_pat_df_updt_aug31')
X_0.to_parquet('/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_X_0_updt_aug31')

# COMMAND ----------

pat_df.groupby('start_SwitchOnHours_quartile')

# COMMAND ----------

# MAGIC %md # Calculate 'realistic' weights
# MAGIC Here, we need to see what percentage of each model's segments are in each age bucket to create weighted model pricing

# COMMAND ----------

for model in pat_df.model.unique():
    print(model)
    sub_df = pat_df[pat_df.model == model]
    print(sub_df.start_SwitchOnHours_quartile.value_counts()/len(sub_df))

# COMMAND ----------


