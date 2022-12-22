# Databricks notebook source
# MAGIC %md #Labels from notebook 09

# COMMAND ----------

# MAGIC %pip install datasets

# COMMAND ----------

# MAGIC %run "./lineage-config"

# COMMAND ----------

# TO DO: Generate more labels? Validate df_best labels?
df = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/inventory_alllabels.csv")
df_best=pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/inventory_toplabels.csv")
df_labeled = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/project_1_at_2022_09_14_18_38_c0e3a543.csv")
print(df_labeled.shape)

# COMMAND ----------

df_labeled = df_labeled.merge(df,left_on=['description','ref_id'],right_on=['product_description__c','product_code'],how='left')
print(df_labeled.shape)

# COMMAND ----------

df_labeled.head()

# COMMAND ----------

# TO DO: should I use the cleaned description or the uncleaned description? Start with the uncleaned description since roberta is case sensitive and might get some meaning from it.
df_labeled.rename(columns={'commodity_x':'commodity'},inplace=True)
df = pd.concat([df_best[['product_description','commodity']],df_labeled[['product_description','commodity']]])
df.dropna(subset=['commodity'],inplace=True)

# COMMAND ----------

print(df.shape)
df.commodity.value_counts()

# COMMAND ----------

df['length'] = df.product_description.apply(len)
df.length.describe()

# COMMAND ----------

commodity_dict = {'meat':0,
    'processed':1,
    'dairy':2,
    'vegetable':3,
    'fruit':4,
    'seafood':5,
    'eggs':6,
    'beverage':7}

# COMMAND ----------

from sklearn.model_selection import train_test_split
df['label'] = df.commodity.map(commodity_dict)
train_data, test_data = train_test_split(df,test_size=.2,random_state=29)
print(train_data.shape)
print(test_data.shape)

# COMMAND ----------

train_data.label.value_counts()

# COMMAND ----------

test_data.label.value_counts()

# COMMAND ----------

from datasets import Dataset
train_data = Dataset.from_pandas(train_data)
test_data = Dataset.from_pandas(test_data)

# COMMAND ----------

from transformers import RobertaTokenizerFast, RobertaForSequenceClassification

#TO DO: Update the tokenizer length to better match the dataset. 512 is probably excessive but it's hard to estimate with byte tokenization
tokenizer = RobertaTokenizerFast.from_pretrained('roberta-base',max_length=512)
model = RobertaForSequenceClassification.from_pretrained('roberta-base', num_labels=8)

# COMMAND ----------

def tokenization(batched_text):
    return tokenizer(batched_text['product_description'], padding = True, truncation=True)


train_data = train_data.map(tokenization, batched = True, batch_size = train_data.shape[0])
test_data = test_data.map(tokenization, batched = True, batch_size = test_data.shape[0])

# COMMAND ----------

train_data.set_format('torch', columns=['input_ids', 'attention_mask', 'label'])
test_data.set_format('torch', columns=['input_ids', 'attention_mask', 'label'])

# COMMAND ----------

from sklearn.metrics import roc_auc_score, precision_recall_fscore_support,f1_score
def compute_metrics(pred):
    labels = pred.label_ids
    preds = pred.predictions.argmax(-1)
    precision, recall, f1, _ = precision_recall_fscore_support(labels, preds, average='macro')
    full_f1 = f1_score(labels,preds, average=None)
    full_f1 = [str(i) for i in full_f1]
    #auc = roc_auc_score(labels,preds,average='macro',multi_class='ovo')
    return {
        'macro_f1': f1,
        'precision': precision,
        'recall': recall,
        #'auc':auc,
        'indiv_f1': ' , '.join(full_f1)
    }

# COMMAND ----------

import mlflow
from transformers import Trainer, TrainingArguments

run_name="lineage-commodity-roberta-v1"
training_args = TrainingArguments(
        output_dir="/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer",
        overwrite_output_dir=True,
        num_train_epochs=20,
        per_device_train_batch_size=48,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        save_steps=500,
        load_best_model_at_end=True,
        seed=29,
        run_name=run_name
        )

trainer = Trainer(
    model=model,
    args=training_args,
    compute_metrics=compute_metrics,
    train_dataset=train_data,
    eval_dataset=test_data
    )
trainer.train()

mlflow.end_run()

# COMMAND ----------

mlflow.end_run()

# COMMAND ----------


