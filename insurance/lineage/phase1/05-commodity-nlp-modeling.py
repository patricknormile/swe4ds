# Databricks notebook source
# MAGIC %md #Format labels for transformer
# MAGIC Labels from notebook 04, select top labels with vector similarities > 0.8

# COMMAND ----------

# MAGIC %pip install datasets

# COMMAND ----------

# MAGIC %run "./lineage-config"

# COMMAND ----------

df = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/inventory_alllabels_v2.csv")

# COMMAND ----------

df.dropna(subset=['commodity'],inplace=True)
df = df[df.score>0.8].copy()
df['product_description'] = df['description'] + ' ' + df['item_category_description']
df['product_description'] = df['product_description'].astype(str)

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
train_ds = Dataset.from_pandas(train_data)
test_ds = Dataset.from_pandas(test_data)

# COMMAND ----------

from transformers import RobertaTokenizerFast, RobertaForSequenceClassification

#See below analysis to find max length of tokenizer. Max was 67, average was 20. Use 60 so that we're not making an unnecessarily large model. Will cut off a few but I think the time gains are worth it.
tokenizer = RobertaTokenizerFast.from_pretrained('roberta-base',max_length=60)
model = RobertaForSequenceClassification.from_pretrained('roberta-base', num_labels=8)

# COMMAND ----------

def tokenization(batched_text):
    return tokenizer(batched_text['product_description'], padding = True, truncation=True)


train_ds = train_ds.map(tokenization, batched = True, batch_size = train_ds.shape[0])
test_ds = test_ds.map(tokenization, batched = True, batch_size = test_ds.shape[0])

# COMMAND ----------

train_ds.set_format('torch', columns=['input_ids', 'attention_mask', 'label'])
test_ds.set_format('torch', columns=['input_ids', 'attention_mask', 'label'])

# COMMAND ----------

# MAGIC %md ## Investigate tokenized lengths
# MAGIC Found max length was 67, average is ~ 20

# COMMAND ----------

"""lengths = []
for i in train_ds:
    lengths.append(i['input_ids'].tolist().index(2))
print(max(length))
plt.hist(lengths)"""

# COMMAND ----------

# MAGIC %md # Train Transformer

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
        num_train_epochs=10,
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
    train_dataset=train_ds,
    eval_dataset=test_ds
    )
trainer.train()

# COMMAND ----------

# MAGIC %md # Evaluate perfomance
# MAGIC Score by hand a sample of results

# COMMAND ----------

from transformers import RobertaTokenizerFast, RobertaForSequenceClassification
tokenizer = RobertaTokenizerFast.from_pretrained('roberta-base',max_length=60)
model = RobertaForSequenceClassification.from_pretrained("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/checkpoint-5930", num_labels=8)

# COMMAND ----------

import mlflow
from transformers import Trainer, TrainingArguments

run_name="lineage-commodity-roberta-v1"
training_args = TrainingArguments(
        output_dir="/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer",
        overwrite_output_dir=True,
        num_train_epochs=10,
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
    train_dataset=train_ds,
    eval_dataset=test_ds
    )

# COMMAND ----------

commodity_inv = {v: k for k, v in commodity_dict.items()}

# COMMAND ----------

from transformers import TextClassificationPipeline
pipe = TextClassificationPipeline(model=model, tokenizer=tokenizer, return_all_scores=True)

test_sample = df.sample(200,random_state=10)
test_sample.reset_index(inplace=True)
preds = pipe(test_sample.product_description.tolist(),return_all_scores=False)
preds = pd.DataFrame(preds)
preds['label'] = preds.label.str.split('_').apply(lambda x: int(x[1]))
preds['commodity'] = preds.label.map(commodity_inv)

# COMMAND ----------

df_preds = preds.join(test_sample,lsuffix='_nlp')

# COMMAND ----------

df_preds.score_nlp.hist()

# COMMAND ----------

# MAGIC %md ## Export to label-studio

# COMMAND ----------

label_json = []
for row in df_preds.iterrows():
    json_i = {
        "data": {
            "description" : str(row[1]['description']) + ' ' + str(row[1]['item_category_description']),
            "ref_id": row[1]["item_code"] 
            }
    }
    label_json.append(json_i)
print(len(label_json))

# COMMAND ----------

import json
json_object = json.dumps(label_json,indent=4)
with open("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/to_label_model_output.json","w") as out:
    out.write(json_object)

# COMMAND ----------

# MAGIC %md ## Evaluate

# COMMAND ----------

labels = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/project_3_at_2022_10_07_16_45_a28e9341.csv")
df_preds['join_key'] = df_preds['description'].astype(str) + ' ' + df_preds['item_category_description'].astype(str)
df_labeled = df_preds.merge(labels,left_on=['item_code','join_key'],right_on=['ref_id','description'])
print(df_labeled.shape)

# COMMAND ----------

print(f"Fraction that were incorrectly labeled = {df_labeled[df_labeled.commodity_nlp!=df_labeled.commodity_y].shape[0]/df_labeled.shape[0]}")
print(f"Fraction where nlp label differs from training label = {df_labeled[df_labeled.commodity_nlp!=df_labeled.commodity_x].shape[0]/df_labeled.shape[0]}")
print(f"Average score of incorrectly labeled products = {df_labeled[df_labeled.commodity_nlp!=df_labeled.commodity_y].score_nlp.mean()}")
print(f"Average score of correctly labeled products = {df_labeled[df_labeled.commodity_nlp==df_labeled.commodity_y].score_nlp.mean()}")

# COMMAND ----------

# Examples with low scores from model. Nothing significant visible here.
df_labeled[df_labeled.score_nlp<.9]

# COMMAND ----------

# Incorrectly labeled examples. Commodity_y is the human assigned label
# Model does bad on seafood. Other examples are due to flaws in the taxonomy. E.g., should onion battered green beans go on vegetable or processed? Chicken salad in meat or processed?
df_labeled[df_labeled.commodity_nlp!=df_labeled.commodity_y][['score_nlp','commodity_nlp','description_x','item_category_description','commodity_y']].sample(10)

# COMMAND ----------

# MAGIC %md # General Thoughts
# MAGIC The model performs well. The real limitation here is the labels. Obviously using the labels created via vector similarities isn't perfect, but does nicely prove that an NLP model is capable of parsing through the abbreviations in the Lineage descriptions. Regarding the labels, it is difficult to even label by hand. There are no clear rules for when a product crosses the line from a raw food into a processed food. I think the processed label is unhelpful and should be modified. <br>
# MAGIC For long term development of a food categorization, we would first need to invest significant time into refining the categories. Alternately, there may be an existing taxonomy we could purchase. However, we would want to consider if such a taxonomy is useful for insurance. We are ultimately sorting goods so that we can assign temperature bands. <br>
# MAGIC Long term, we could also pursue an alternate model that uses description ngrams plus tabular data from the Lineage tables (e.g., weights, box sizes, temperatures). It's not clear to me how to combine tabular meta-deta with text descriptions. More research is needed.

# COMMAND ----------


