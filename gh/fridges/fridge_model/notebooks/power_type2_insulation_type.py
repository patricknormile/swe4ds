# Databricks notebook source
import numpy as np
import pandas as pd
from sklearn.linear_model import RidgeClassifierCV,LogisticRegression
from sklearn.pipeline import make_pipeline
from sktime.transformations.panel.rocket import Rocket
from sktime.classification.kernel_based import Arsenal
from sklearn.ensemble import GradientBoostingClassifier
from collections import defaultdict
import pickle as pkl
random_seed = 42

# COMMAND ----------

#read in data
partitioned_ts = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/six_week_split_ts.p')
fridge_meta = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/fridge_meta.p')


# COMMAND ----------

def partition_split(fridge_ts,
                    meta_ts,
                    length,
                    category,
                    classes,
                    random_seed,
                    partition_flag,
                    partitioned_ts):
    '''
    splits a fridge's time series into subseries of a specified length, subsets it on the desired classes,
        then does a train/val/test split on those subsequences, ensuring that each group has each class relatively equally represented

    returns the ts df partitioned into said subseries and the train/val/test splits
    kwargs:
    -- fridge_ts: dataframe of fridge time series
    -- meta_ts: dataframe of contextual info for said fridges
    -- length: int for length of desired subseries in 10 minute readings
    -- category: string of category (eg power, type, make/model) to classify
    -- classes: list of strings of classes in that category
    -- random_seed: int random seed
    '''
    #split ts into subseries
    if partition_flag:
        print('partitioning')
        partitioned_ts = partition_all(fridge_ts,length)
        print('partitioned!')

    #merge with meta
    combined = pd.merge(left = partitioned_ts, right = meta_ts, left_on = 'cnt_id', right_on = 'id')

    #filter down to desired classes
    class_ts = combined[combined[category].isin(classes)]

    #format to fit in rocket
    #each instance needs to be a row, with the ts as an array in that row
    x_formatted = class_ts.groupby('sub_id',as_index=False).agg({'temperature':lambda x:list(x)})
    #needs to be of uniform lengths, so trim down to shorttest
    min_len = min(x_formatted.temperature.apply(lambda x:len(x)))
    x_formatted['temperature'] = x_formatted['temperature'].apply(lambda x:np.array(x[:min_len]))
    y_formatted = class_ts.groupby('sub_id',as_index=False).agg({category:lambda x:x.iloc[0]})

    #record the proportion that each class represents in the dataset
    proportion_dict = defaultdict()
    for cat in classes:
        proportion_dict[cat] = len(y_formatted[y_formatted[category] == cat])/len(y_formatted)

    print(proportion_dict)
    #now start checking how many instances of each fridge and class we have
    agg = class_ts.groupby('cnt_id').sub_id.count() #this is how many partitions per container
    #the point here is to make train/test/val splits with each container only
    #belonging to one of the train/test/val sets (rather than being spread across them)

    print('agged!')



    #here, we do a train/val/test/split, then check to ensure that each split has each class
    #roughly propotionally represented. if not, change the random seed and try again til they do
    run = True
    while run:
        print('trying to split')
        #shuffle our ids
        agg = agg.sample(frac=1,random_state=random_seed)

        #divide the ideas by the ones that account for the first 60% our of readings, then the next 20%, then the last 20%
        train_ids = agg[agg.cumsum() < int(len(class_ts)*.6)].index
        val_ids = agg[(agg.cumsum() > int(len(class_ts)*.6)) & 
                    (agg.cumsum() < int(len(class_ts)*.8))].index
        test_ids = agg[agg.cumsum() > int(len(class_ts)*.8)].index

        #use these ideas to make our splits
        x_train = x_formatted[x_formatted.sub_id.apply(lambda x:x.split('_')[0]).isin(train_ids)]
        x_val = x_formatted[x_formatted.sub_id.apply(lambda x:x.split('_')[0]).isin(val_ids)]
        x_test = x_formatted[x_formatted.sub_id.apply(lambda x:x.split('_')[0]).isin(test_ids)]

        y_train = y_formatted[x_formatted.sub_id.apply(lambda x:x.split('_')[0]).isin(train_ids)]
        y_val = y_formatted[x_formatted.sub_id.apply(lambda x:x.split('_')[0]).isin(val_ids)]
        y_test = y_formatted[x_formatted.sub_id.apply(lambda x:x.split('_')[0]).isin(test_ids)]

        #now iterate over splits and make sure each class has a roughly proportional number of instances of each class
        #add one to the counter if it does, and if counter reaches right number end loop
        counter = 0
        for cat in classes:

            print(cat,'train proportion:',(len(y_train[y_train[category] == cat])/len(y_train)))
            if (((len(y_train[y_train[category] == cat])/len(y_train)) < proportion_dict[cat]*1.25) & 
                ((len(y_train[y_train[category] == cat])/len(y_train)) > proportion_dict[cat]*0.75)):
                counter += 1

            print(cat,'val proportion:',(len(y_val[y_val[category] == cat])/len(y_val)))
            if (((len(y_val[y_val[category] == cat])/len(y_val)) < proportion_dict[cat]*1.25) & 
                ((len(y_val[y_val[category] == cat])/len(y_val)) > proportion_dict[cat]*0.75)):
                counter += 1

            print(cat,'test proportion:',(len(y_test[y_test[category] == cat])/len(y_test)))
            if (((len(y_test[y_test[category] == cat])/len(y_test)) < proportion_dict[cat]*1.25) & 
                ((len(y_test[y_test[category] == cat])/len(y_test)) > proportion_dict[cat]*0.75)):
                counter += 1
        if counter == (len(classes)*3):
            #if good split, save these splits and move on
            run = False
            print('got a good split!')
        
        #increase random seed and try again if bad split if bad split
        random_seed += 1
    
    return partitioned_ts,x_train,x_val,x_test,y_train,y_val,y_test

def run_rocket(x_train,
               x_val,
               y_train,
               y_val,
               category,
               num_kernels):

    #instantiate rocket
    rocket = Rocket(num_kernels=num_kernels,n_jobs=-1)
    rocket.fit(x_train[['temperature']])
    print('fit rocket')

    #transform train set
    x_train_transform = rocket.transform(x_train[['temperature']])
    print('transformed train')

    #train classifier
    classifier = RidgeClassifierCV(alphas=np.logspace(-3, 3, 100), normalize=True)
    classifier.fit(x_train_transform, y_train[[category]])
    print('trained classifier')

    #val time baby
    x_val_transform = rocket.transform(x_val[['temperature']])
    print('transformed val')

    print(classifier.score(x_val_transform, y_val[[category]]))

    return rocket, classifier, x_train_transform, x_val_transform

def run_rocket_tree(x_train,
                    x_val,
                    y_train,
                    y_val,
                    category,
                    num_kernels):

    #instantiate rocket
    rocket = Rocket(num_kernels=num_kernels,n_jobs=-1)
    rocket.fit(x_train[['temperature']])
    print('fit rocket')

    #transform train set
    x_train_transform = rocket.transform(x_train[['temperature']])
    print('transformed train')

    #train classifier
    classifier = GradientBoostingClassifier()
    classifier.fit(X=x_train_transform, y=y_train[[category]])
    print('trained classifier')

    #val time baby
    x_val_transform = rocket.transform(x_val[['temperature']])
    print('transformed val')

    print(classifier.score(x_val_transform, y_val[[category]]))

    return rocket, classifier, x_train_transform, x_val_transform

def prep_n_model(fridge_ts,
                 meta_ts,
                 length,
                 category,
                 classes,
                 random_seed,
                 partition_flag,
                 partitioned_ts,
                 clf_type,
                 num_kernels=10000):
    
    partitioned_ts,x_train,x_val,x_test,y_train,y_val,y_test = partition_split(fridge_ts = fridge_ts,
                                                                                meta_ts = meta_ts,
                                                                                length =length,
                                                                                category = category,
                                                                                classes = classes,
                                                                                random_seed = random_seed,
                                                                                partition_flag = partition_flag,
                                                                                partitioned_ts = partitioned_ts)

    if clf_type == 'logistic':
        rocket, classifier, x_train_transform, x_val_transform = run_rocket(x_train,
                                                                            x_val,
                                                                            y_train,
                                                                            y_val,
                                                                            category,
                                                                            num_kernels)
    elif clf_type == 'tree':
        rocket, classifier, x_train_transform, x_val_transform = run_rocket_tree(x_train,
                                                                                 x_val,
                                                                                 y_train,
                                                                                 y_val,
                                                                                 category,
                                                                                 num_kernels)
    return [rocket,classifier,x_val,x_val_transform,y_val,classifier.score(x_val_transform, y_val[[category]])]

# COMMAND ----------

#DON'T RUN UNLESS YOU WANNA BE HERE FOR A WHILE
#need to create empty fridge_ts var since we aren't reparitioning it
#should be solved by designing above funcs better
fridge_ts = '_'
#do our train test split for power
partitioned_ts,pw_x_train,pw_x_val,pw_x_test,pw_y_train,pw_y_val,pw_y_test = partition_split(fridge_ts = fridge_ts,
                                                                                               meta_ts = fridge_meta,
                                                                                               length =6*24*7*6,
                                                                                               category = 'power',
                                                                                               classes = ['electric','electric/gas','solar direct drive'],
                                                                                               random_seed = random_seed,
                                                                                               partition_flag=False,
                                                                                               partitioned_ts=partitioned_ts)

# COMMAND ----------

# save em
# pw_x_train.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_x_train.p')
# pw_y_train.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_y_train.p')
# pw_x_val.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_x_val.p')
# pw_y_val.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_y_val.p')
# pw_x_test.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_x_test.p')
# pw_y_test.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_y_test.p')


# COMMAND ----------

#load em
pw_x_train = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_x_train.p')
pw_y_train = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_y_train.p')
pw_x_val = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_x_val.p')
pw_y_val = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_y_val.p')
pw_x_test = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_x_test.p')
pw_y_test = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_y_test.p')

# COMMAND ----------

#instantiate rocket
rocket = Rocket(num_kernels=10000,n_jobs=-1,random_state=random_seed)
rocket.fit(pw_x_train[['temperature']])
print('fit rocket')
#transform our data
# pw_x_train_transform = rocket.transform(pw_x_train[['temperature']])
# print('transformed train')
# pw_x_val_transform = rocket.transform(pw_x_val[['temperature']])
# print('transformed val')


# COMMAND ----------

# save em
# pw_x_train_transform.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_x_train_transform.p')
# pw_x_val_transform.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_x_val_transform.p')

#load em
pw_x_train_transform = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_x_train_transform.p')
pw_x_val_transform = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/pw_x_val_transform.p')

# COMMAND ----------

classifier = GradientBoostingClassifier(learning_rate=0.05,
                                        n_estimators=100,
                                        max_depth=5,
                                        min_samples_split=2,
                                        subsample=.6,
                                        min_samples_leaf=.1,
                                        max_features='sqrt')
classifier.fit(X=pw_x_train_transform, y=pw_y_train['power'])
train_score = classifier.score(pw_x_train_transform, pw_y_train['power'])
print('train score',train_score)
val_score = classifier.score(pw_x_val_transform, pw_y_val['power'])
print('val_score score',val_score)

# COMMAND ----------

def create_eval_df(true,preds):
    eval_df = pd.DataFrame()
    eval_df['true'] = true
    eval_df['pred'] = preds
    eval_df['correct'] = (eval_df.true==eval_df.pred)
    return eval_df

# COMMAND ----------

#nice big goose egg on SDD fridges
eval_df = create_eval_df(pw_y_val['power'],classifier.predict(pw_x_val_transform))
eval_df[eval_df.true == 'solar direct drive'].correct.mean()

# COMMAND ----------

#try reducing n kernels like before
classifier = GradientBoostingClassifier(learning_rate=0.05,
                                        n_estimators=100,
                                        max_depth=5,
                                        min_samples_split=2,
                                        subsample=.6,
                                        min_samples_leaf=.1,
                                        max_features='sqrt')
classifier.fit(X=pw_x_train_transform.loc[:,::10], y=pw_y_train['power'])
train_score = classifier.score(pw_x_train_transform.loc[:,::10], pw_y_train['power'])
print('train score',train_score)
val_score = classifier.score(pw_x_val_transform.loc[:,::10], pw_y_val['power'])
print('val_score score',val_score)


# COMMAND ----------

#another nice goose egg
eval_df = create_eval_df(pw_y_val['power'],classifier.predict(pw_x_val_transform.loc[:,::10]))
eval_df[eval_df.true == 'solar direct drive'].correct.mean()

# COMMAND ----------

#quickly throw together to see if adjusting threshold effects performance
val_proba = classifier.predict_proba(pw_x_val_transform.loc[:,::10])
#if p_sdd > 0.1, give SDD
adj_val_preds = np.where(val_proba[:,2] >= 0.1,'solar direct drive','other')


# COMMAND ----------

adj_val_eval_df = pd.DataFrame()
adj_val_eval_df['true'] = pw_y_val.power
adj_val_eval_df['pred'] = classifier.predict(pw_x_val_transform.loc[:,::10])
adj_val_eval_df['adj_pred'] = adj_val_preds
adj_val_eval_df['elec_prob'] = val_proba[:,0]
adj_val_eval_df['elec_gas_prob'] = val_proba[:,1]
adj_val_eval_df['sdd_prob'] = val_proba[:,2]

# COMMAND ----------

adj_val_eval_df[adj_val_eval_df.true == 'solar direct drive'].sdd_prob.mean()

# COMMAND ----------

adj_val_eval_df[adj_val_eval_df.true != 'solar direct drive'].sdd_prob.mean()

# COMMAND ----------

#nope
#but potentially worth noting that it's saying they're all electric
adj_val_eval_df[adj_val_eval_df.true == 'solar direct drive']

# COMMAND ----------

from sklearn.multiclass import OneVsRestClassifier

# COMMAND ----------

classifier = GradientBoostingClassifier(learning_rate=0.05,
                                        n_estimators=100,
                                        max_depth=5,
                                        min_samples_split=2,
                                        subsample=.6,
                                        min_samples_leaf=.1,
                                        max_features='sqrt')
ovr = OneVsRestClassifier(classifier)
ovr.fit(X=pw_x_train_transform.loc[:,::10], y=pw_y_train['power'])

# COMMAND ----------

train_score = ovr.score(pw_x_train_transform.loc[:,::10], pw_y_train['power'])
print('train score',train_score)
val_score = ovr.score(pw_x_val_transform.loc[:,::10], pw_y_val['power'])
print('val_score score',val_score)

# COMMAND ----------

#balls
eval_df = create_eval_df(pw_y_val['power'],ovr.predict(pw_x_val_transform.loc[:,::10]))
eval_df[eval_df.true == 'solar direct drive'].correct.mean()

# COMMAND ----------

eval_df[eval_df.true == 'solar direct drive']

# COMMAND ----------

from imblearn.over_sampling import SMOTE
from collections import Counter

# COMMAND ----------

counter = Counter(pw_y_train['power'])
counter

# COMMAND ----------

oversample = SMOTE()
X_train, y_train = oversample.fit_resample(pw_x_train_transform, pw_y_train['power'])

# COMMAND ----------

y_train.value_counts()

# COMMAND ----------

classifier = GradientBoostingClassifier(learning_rate=0.05,
                                        n_estimators=100,
                                        max_depth=5,
                                        min_samples_split=2,
                                        subsample=.6,
                                        min_samples_leaf=.1,
                                        max_features='sqrt')
classifier.fit(X=X_train.loc[:,::10], y=y_train)
train_score = classifier.score(X_train.loc[:,::10], y_train)
print(train_score)

# COMMAND ----------

#does worse...
val_score = classifier.score(pw_x_val_transform.loc[:,::10], pw_y_val['power'])
print(val_score)

# COMMAND ----------

#whaaaa it got one right. ONE RIGHT
eval_df = create_eval_df(pw_y_val.power,classifier.predict(pw_x_val_transform.loc[:,::10]))
eval_df[eval_df.true == 'solar direct drive'].correct.mean()

# COMMAND ----------

eval_df[eval_df.true == 'solar direct drive']

# COMMAND ----------

'''
Time to move on to insulaton type
'''

# COMMAND ----------

#ONLY RUN IF YOU HAVE NO RESPECT FOR YOUR TIME
fridge_ts = '_'
ins_partitioned_ts,ins_x_train,ins_x_val,ins_x_test,ins_y_train,ins_y_val,ins_y_test = partition_split(fridge_ts = fridge_ts,
                                                                                                       meta_ts = fridge_meta,
                                                                                                       length =6*24*7*6,
                                                                                                       category = 'broad_type',
                                                                                                       classes = ['icelined','non_icelined'],
                                                                                                       random_seed = random_seed,
                                                                                                       partition_flag=False,
                                                                                                       partitioned_ts=partitioned_ts)

# COMMAND ----------

# ins_x_train.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_x_train.p')
# ins_y_train.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_y_train.p')
# ins_x_val.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_x_val.p')
# ins_y_val.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_y_val.p')
# ins_x_test.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_x_test.p')
# ins_y_test.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_y_test.p')

ins_x_train = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_x_train.p')
ins_y_train = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_y_train.p')
ins_x_val = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_x_val.p')
ins_y_val = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_y_val.p')
ins_x_test = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_x_test.p')
ins_y_test = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_y_test.p')

# COMMAND ----------

rocket = Rocket(num_kernels=10000,n_jobs=-1,random_state=random_seed,normalise=True)
rocket.fit(ins_x_train[['temperature']])
print('fit rocket')
# ins_x_train_transform = rocket.transform(ins_x_train[['temperature']])
# print('transformed train')
# ins_x_val_transform = rocket.transform(ins_x_val[['temperature']])
# print('transformed val')

# COMMAND ----------

# ins_x_train_transform.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_x_train_transform.p')
# ins_x_val_transform.to_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_x_val_transform.p')

ins_x_train_transform = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_x_train_transform.p')
ins_x_val_transform = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/fridges/stash/ins_x_val_transform.p')

# COMMAND ----------

classifier = GradientBoostingClassifier(learning_rate=0.05,
                                        n_estimators=100,
                                        max_depth=5,
                                        min_samples_split=2,
                                        subsample=.6,
                                        min_samples_leaf=0.1,
                                        max_features='sqrt',
                                        random_state=random_seed)
classifier.fit(X=ins_x_train_transform.loc[:,::2], y=ins_y_train['broad_type'])
train_score = classifier.score(ins_x_train_transform.loc[:,::2], ins_y_train['broad_type'])
print('train score',train_score)
val_score = classifier.score(ins_x_val_transform.loc[:,::2], ins_y_val['broad_type'])
print('val_score score',val_score)

# COMMAND ----------

#try adjusting decision threshold
adj_val_eval_df = pd.DataFrame()
adj_val_eval_df['true'] = ins_y_val.broad_type
adj_val_eval_df['pred'] = classifier.predict(ins_x_val_transform)
adj_val_eval_df['il_prob'] = classifier.predict_proba(ins_x_val_transform)[:,0]
adj_val_eval_df['nil_prob'] = classifier.predict_proba(ins_x_val_transform)[:,1]

# COMMAND ----------

for thresh in [.1,.2,.3,.4,.5,.6,.7,.8,.9]:
    adj_val_eval_df['adj_pred'] = np.where(adj_val_eval_df.il_prob >= thresh,'icelined','non_icelined')
    print('icelined threshold:',thresh)
    print('accuracy:',(adj_val_eval_df.true == adj_val_eval_df.adj_pred).mean())

# COMMAND ----------

#but really no improvement and just messes with the class accuracies
adj_val_eval_df['adj_pred'] = np.where(adj_val_eval_df.il_prob >= .7,'icelined','non_icelined')
il_sub = adj_val_eval_df[adj_val_eval_df.true == 'icelined']
(il_sub.true == il_sub.adj_pred).mean()

# COMMAND ----------

nil_sub = adj_val_eval_df[adj_val_eval_df.true == 'non_icelined']
(nil_sub.true == nil_sub.adj_pred).mean()

# COMMAND ----------

print((il_sub.true == il_sub.pred).mean())
print((nil_sub.true == nil_sub.pred).mean())

# COMMAND ----------

#its grid search time bb
full_param_arr = []
for max_depth in range(2,11,2):
    for min_samples_split in range(2,21,4):
        for subsample in [.6,.7,.75,.8,.85,.9]:
            for min_samples_leaf in [0.00001,.05,.1]:
                print(f'max_depth:{max_depth},min_samples_split:{min_samples_split},subsample:{subsample},min_samples_leaf:{min_samples_leaf}')
                classifier = GradientBoostingClassifier(learning_rate=0.05,
                                                        n_estimators=100,
                                                        max_depth=max_depth,
                                                        min_samples_split=min_samples_split,
                                                        subsample=subsample,
                                                        min_samples_leaf=min_samples_leaf,
                                                        max_features='sqrt',
                                                        random_state=random_seed)
                classifier.fit(X=ins_x_train_transform, y=ins_y_train['broad_type'])
                train_score = classifier.score(ins_x_train_transform, ins_y_train['broad_type'])
                print('raw train score',train_score)
                val_score = classifier.score(ins_x_val_transform, ins_y_val['broad_type'])
                print('raw val score',val_score)
                
                probs = classifier.predict_proba(ins_x_val_transform)
                adj_val_score_arr = []
                #still search this just for kicks
                for thresh in [.1,.2,.3,.4,.5,.6,.7,.8,.9]:
                    adj_preds = np.where(probs[:,0] >= thresh,'icelined','non_icelined')
                    adj_val_score_arr.append((adj_preds == ins_y_val['broad_type']).mean())
                best_adj_acc = max(adj_val_score_arr)
                best_thresh = (adj_val_score_arr.index(best_adj_acc)/10)+.1
                print('adj val score:',best_adj_acc)
                full_param_arr.append([max_depth,min_samples_split,subsample,min_samples_leaf,best_thresh,train_score,val_score,best_adj_acc])

# COMMAND ----------

full_param_df = pd.DataFrame(full_param_arr,columns = ['max_depth','min_samples_split','subsample','min_samples_leaf','best_thresh','train_score','val_score','adj_val_score']
                            )

# COMMAND ----------

full_param_df[full_param_df.adj_val_score==full_param_df.adj_val_score.max()]

# COMMAND ----------

full_param_df[full_param_df.val_score==full_param_df.val_score.max()]

# COMMAND ----------

full_param_df[full_param_df.train_score <= .95][full_param_df[full_param_df.train_score <= .95].val_score == full_param_df[full_param_df.train_score <= .95].val_score.max()].head()

# COMMAND ----------

#and downsampling beats all of that anyways
classifier = GradientBoostingClassifier(learning_rate=0.05,
                                        n_estimators=200,
                                        max_depth=1,
                                        min_samples_split=10,
                                        subsample=.8,
                                        min_samples_leaf=.05,
                                        max_features='sqrt',
                                        random_state=random_seed)
classifier.fit(X=ins_x_train_transform.loc[:,::2], y=ins_y_train['broad_type'])
train_score = classifier.score(ins_x_train_transform.loc[:,::2], ins_y_train['broad_type'])
print('raw train score',train_score)
val_score = classifier.score(ins_x_val_transform.loc[:,::2], ins_y_val['broad_type'])
print('raw val score',val_score)

# COMMAND ----------

ins_x_train_transform.loc[:,::10].shape

# COMMAND ----------

ins_x_train_transform.shape

# COMMAND ----------

full_param_arr = []
for max_depth in [1,2,3]:
    for min_samples_split in range(2,21,4):
        for subsample in [.6,.7,.8,.9]:
            for min_samples_leaf in [0.00001,.05,.1]:
                print(f'max_depth:{max_depth},min_samples_split:{min_samples_split},subsample:{subsample},min_samples_leaf:{min_samples_leaf}')
                classifier = GradientBoostingClassifier(learning_rate=0.05,
                                                        n_estimators=100,
                                                        max_depth=max_depth,
                                                        min_samples_split=min_samples_split,
                                                        subsample=subsample,
                                                        min_samples_leaf=min_samples_leaf,
                                                        max_features='sqrt',
                                                        random_state=random_seed)
                classifier.fit(X=ins_x_train_transform.iloc[:,::2], y=ins_y_train['broad_type'])
                train_score = classifier.score(ins_x_train_transform.iloc[:,::2], ins_y_train['broad_type'])
                print('raw train score',train_score)
                val_score = classifier.score(ins_x_val_transform.iloc[:,::2], ins_y_val['broad_type'])
                print('raw val score',val_score)
                
                probs = classifier.predict_proba(ins_x_val_transform.iloc[:,::2])
                adj_val_score_arr = []
                for thresh in [.1,.2,.3,.4,.5,.6,.7,.8,.9]:
                    adj_preds = np.where(probs[:,0] >= thresh,'icelined','non_icelined')
                    adj_val_score_arr.append((adj_preds == ins_y_val['broad_type']).mean())
                best_adj_acc = max(adj_val_score_arr)
                best_thresh = (adj_val_score_arr.index(best_adj_acc)/10)+.1
                print('adj val score:',best_adj_acc)
                full_param_arr.append([max_depth,min_samples_split,subsample,min_samples_leaf,best_thresh,train_score,val_score,best_adj_acc])

# COMMAND ----------

#but no real lift from grid searching that
classifier = GradientBoostingClassifier(learning_rate=0.05,
                                        n_estimators=200,
                                        max_depth=1,
                                        min_samples_split=2,
                                        subsample=.8,
                                        min_samples_leaf=.05,
                                        max_features='sqrt',
                                        random_state=random_seed)
classifier.fit(X=ins_x_train_transform.loc[:,::2], y=ins_y_train['broad_type'])
train_score = classifier.score(ins_x_train_transform.loc[:,::2], ins_y_train['broad_type'])
print('raw train score',train_score)
val_score = classifier.score(ins_x_val_transform.loc[:,::2], ins_y_val['broad_type'])
print('raw val score',val_score)

# COMMAND ----------



# COMMAND ----------



# COMMAND ----------

#let's try smotin'
oversample = SMOTE()
smote_X_train, smote_y_train = oversample.fit_resample(ins_x_train_transform, ins_y_train['broad_type'])

# COMMAND ----------

#a bit worse
classifier = GradientBoostingClassifier(learning_rate=0.05,
                                        n_estimators=100,
                                        max_depth=2,
                                        min_samples_split=10,
                                        subsample=.8,
                                        min_samples_leaf=.05,
                                        max_features='sqrt',
                                        random_state=random_seed)
classifier.fit(X=smote_X_train.loc[:,::2], y=smote_y_train)
train_score = classifier.score(ins_x_train_transform.loc[:,::2], ins_y_train['broad_type'])
print('raw train score',train_score)
val_score = classifier.score(ins_x_val_transform.loc[:,::2], ins_y_val['broad_type'])
print('raw val score',val_score)

# COMMAND ----------

val_preds = classifier.predict(ds_ins_x_val_transform.loc[:,::10])
val_eval_df = pd.DataFrame()
val_eval_df['sub_id'] = ins_y_val.sub_id
val_eval_df['true'] = ins_y_val.broad_type
val_eval_df['pred'] = val_preds
val_eval_df['correct'] = (val_eval_df.true==val_eval_df.pred)

# COMMAND ----------

val_eval_df[val_eval_df.true == 'icelined'].correct.mean()

# COMMAND ----------

val_eval_df[val_eval_df.true != 'icelined'].correct.mean()

# COMMAND ----------

#woud get same result if we let the labels for different series for same container 'vote'
val_eval_df['asset_id'] = val_eval_df.sub_id.apply(lambda x:x.split('_')[0])
agged = val_eval_df.groupby('asset_id',as_index=False).correct.mean()
agged[agged.correct > .5].shape

# COMMAND ----------



# COMMAND ----------



# COMMAND ----------

'''
TRYING OTHER APPROACHES FOR POWER
'''

# COMMAND ----------

#one vs rest for SDD, but have that be logistic regression with weighted cost func
ovr_pw_y_train = pw_y_train.copy()
ovr_pw_y_train['power'] = np.where(ovr_pw_y_train['power'] != 'solar direct drive','other',ovr_pw_y_train['power'])

ovr_pw_y_val = pw_y_val.copy()
ovr_pw_y_val['power'] = np.where(ovr_pw_y_val['power'] != 'solar direct drive','other',ovr_pw_y_val['power'])

# COMMAND ----------

ovr_pw_y_val.power.value_counts()

# COMMAND ----------

#now trying to isolate SDD via weighted cost func
weights = {'other':1,'solar direct drive':100}
classifier = LogisticRegression(C=1)
classifier.fit(X=pw_x_train_transform.loc[:,::2], y=ovr_pw_y_train['power'])
train_score = classifier.score(pw_x_train_transform.loc[:,::2], ovr_pw_y_train['power'])
print('raw train score',train_score)
val_score = classifier.score(pw_x_val_transform.loc[:,::2], ovr_pw_y_val['power'])
print('raw val score',val_score)

# COMMAND ----------

val_preds = classifier.predict(pw_x_val_transform.loc[:,::10])
val_eval_df = pd.DataFrame()
val_eval_df['sub_id'] = pw_y_val.sub_id
val_eval_df['true'] = pw_y_val.power
val_eval_df['pred'] = val_preds
val_eval_df['correct'] = (val_eval_df.true==val_eval_df.pred)

# COMMAND ----------

#still nada
val_eval_df[val_eval_df.true == 'solar direct drive']

# COMMAND ----------

#lets get creative
from sktime.classification.interval_based import TimeSeriesForestClassifier,RandomIntervalSpectralForest

# COMMAND ----------

#need to reformat data for these new algos
boss_x_train = []
for arr in pw_x_train.temperature:
    boss_x_train.append([arr])
boss_x_train = np.array(boss_x_train)

boss_x_val = []
for arr in pw_x_val.temperature:
    boss_x_val.append([arr])
boss_x_val = np.array(boss_x_val)


# COMMAND ----------

#down sample to scale our ts better to the size of the windows it picks
boss_x_train[:,:,::6].shape

# COMMAND ----------

#OVR using RISE
classifier = RandomIntervalSpectralForest(n_estimators=100,n_jobs=-1,random_state=random_seed)
classifier.fit(X=boss_x_train[:,:,::6], y=pw_y_train['power'].replace({'electric':'other','electric/gas':'other'}))
train_score = classifier.score(boss_x_train[:,:,::6], pw_y_train['power'].replace({'electric':'other','electric/gas':'other'}))
print('raw train score',train_score)
val_score = classifier.score(boss_x_val[:,:,::6], pw_y_val['power'].replace({'electric':'other','electric/gas':'other'}))
print('raw val score',val_score)

# COMMAND ----------

pw_y_train['power'].replace({'electric':'other','electric/gas':'other'})

# COMMAND ----------

val_preds = classifier.predict(boss_x_val)
val_eval_df = pd.DataFrame()
val_eval_df['sub_id'] = pw_y_val.sub_id
val_eval_df['true'] = pw_y_val.power
val_eval_df['pred'] = val_preds
val_eval_df['correct'] = (val_eval_df.true==val_eval_df.pred)

# COMMAND ----------

#nothing burger
val_eval_df[val_eval_df.true == 'solar direct drive']

# COMMAND ----------

#let's get detailed with the patterns
import seaborn as sns
import matplotlib.pyplot as plt
%matplotlib inline
pd.Series(boss_x_val[8,0,:1008]).plot()

# COMMAND ----------

pw_y_val.reset_index()[pw_y_val.reset_index().power == 'solar direct drive']

# COMMAND ----------

#the one fridge in the val set just happens to have really weak daily periodicity
pd.Series(boss_x_val[88,0,1200:2208:]).plot()

# COMMAND ----------

from statsmodels.tsa.stattools import acf, acf
acf = acf(x=boss_x_val[88,0,1200:2208:],nlags=200)
pd.Series(acf).plot()

# COMMAND ----------

#a couple of failed attempts to find a way to separate the two distributions of ACFs
from statsmodels.tsa.stattools import acf, pacf

def calc_acf_val(ts):
    ts_acfs = []
    for i in range(1,4):
        sub_ts = ts[0,(i-1)*2018:i*2018]
        ts_acf = acf(x=sub_ts,nlags=200)
        ts_acfs.append(ts_acf)
        
    return ts_acfs

def extract_acfs_class(ts_arr):
    print('n ts:',ts_arr.shape)
    master_acfs = []
    for n,ts in enumerate(ts_arr):
        if n%10 == 0:
            print(n)
        ts_acfs = calc_acf_val(ts)
        for ts_acf in ts_acfs:
            master_acfs.append(ts_acf)
    return np.array(master_acfs)

# COMMAND ----------

sdd_ixs = list(pw_y_val.reset_index()[pw_y_val.reset_index().power == 'solar direct drive'].index)
sdd_tss = boss_x_train[sdd_ixs]
sdd_acfs = extract_acfs_class(sdd_tss)

# COMMAND ----------

sdd_acfs[:,140:150]
np.median(np.amax(sdd_acfs[:,140:150], axis=1))

# COMMAND ----------

np.amax(sdd_acfs[:,140:150], axis=1)[np.amax(sdd_acfs[:,140:150], axis=1) > .3]

# COMMAND ----------

np.median(np.amin(sdd_acfs[:,48:96], axis=1))

# COMMAND ----------

nsdd_ixs = list(pw_y_val.reset_index()[pw_y_val.reset_index().power != 'solar direct drive'].index)
nsdd_tss = boss_x_train[nsdd_ixs]
nsdd_acfs = extract_acfs_class(nsdd_tss)

# COMMAND ----------

#look at the non-SDD ACFs, still see a good bit of daily periodcity...
for arr in nsdd_acfs:
    pd.Series(arr).plot(alpha = .1)

# COMMAND ----------

#and some for the SDD ACFs, but by no means overwhelming
for arr in sdd_acfs:
    pd.Series(arr).plot(alpha = .1)

# COMMAND ----------

nsdd_day_maxes = np.amax(nsdd_acfs[:,140:150], axis=1)
np.median(np.amax(nsdd_acfs[:,140:150], axis=1))


# COMMAND ----------

nsdd_day_maxes.shape

# COMMAND ----------

nsdd_day_maxes[nsdd_day_maxes < .21].shape

# COMMAND ----------

np.median(np.amax(nsdd_acfs[:,48:96], axis=1))

# COMMAND ----------

#last gasp, try time series forest
classifier = TimeSeriesForestClassifier(n_estimators=200,n_jobs=-1,random_state=random_seed)
classifier.fit(X=boss_x_train, y=pw_y_train['power'].replace({'electric':'other','electric/gas':'other'}))
train_score = classifier.score(boss_x_train, pw_y_train['power'].replace({'electric':'other','electric/gas':'other'}))
print('raw train score',train_score)
val_score = classifier.score(boss_x_val, pw_y_val['power'].replace({'electric':'other','electric/gas':'other'}))
print('raw val score',val_score)

# COMMAND ----------

val_preds = classifier.predict(boss_x_val)
val_eval_df = pd.DataFrame()
val_eval_df['sub_id'] = pw_y_val.sub_id
val_eval_df['true'] = pw_y_val.power.replace({'electric':'other','electric/gas':'other'})
val_eval_df['pred'] = val_preds
val_eval_df['correct'] = (val_eval_df.true==val_eval_df.pred)

# COMMAND ----------

#nada
val_eval_df[val_eval_df.true == 'solar direct drive']

# COMMAND ----------

val_eval_df['pred'].value_counts()

# COMMAND ----------


