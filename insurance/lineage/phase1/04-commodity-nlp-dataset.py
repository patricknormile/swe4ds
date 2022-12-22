# Databricks notebook source
# MAGIC %md # Generate Categories for NLP modeling
# MAGIC Strategy: Pre-label a selection of broad commodities using examples with high vector similarities between the cleaned product description and the categories. Go through those labels by hand and correct any issues. Possibly supplement with some lower similarities for the smaller categories. <br>
# MAGIC Probably should also randomly generate some goods to label by hand also to help address any bias introduced by using the similarities for labeling.

# COMMAND ----------

# MAGIC %run "./lineage-config"

# COMMAND ----------

cat_names = [
    'seafood',
    'meat',
    'eggs',
    'dairy',
    'fruit',
    'vegetable',
    'processed',
    'beverage',
    'durable'
]
#Long version for similarity labeling
cat_long = [
    'seafood fish shellfish shrimp mollusk crustacean',
    'meat beef cow veal bison lamb sheep mutton pork pig venison deer poultry chicken turkey duck qauil ham sausage bacon prosciutto',
    'eggs',
    'dairy butter milk cheese yogurt cream',
    'fruit avocado kiwi watermelon banana canteloupe grape mango melon papaya peach pear plum blackberry blueberry berry cherry cranberry grapefruit lemon lime nectarine orange pineapple raspberry strawberry tangerine apple apricot pineapple', 
    'vegetable beets broccoli cabbage carrot cauliflower bean leek lettuce potato pumpkin squash tomato',
    'processed dried canned meals ready sandwich dip pizza bread donut cookies rolls candy chocolate brownie cake pasta',
    'beverage coffee tea juice alcohol'
    'durable paper plastic boxes cardbard plates cutlery'
]

#This is still a lot of categories.... we'll see.

# COMMAND ----------

# MAGIC %md ## Generate initial labels
# MAGIC Use the first technique created in 08-nlp-goods-classification to auto generate some high accuracy labels. 

# COMMAND ----------

import spacy
import nltk
nltk.download('punkt')
from nltk.metrics.distance import edit_distance

# COMMAND ----------

# MAGIC %sh
# MAGIC pip install "https://github.com/explosion/spacy-models/releases/download/en_core_web_lg-3.2.0/en_core_web_lg-3.2.0.tar.gz"

# COMMAND ----------

nlp = spacy.load('en_core_web_lg')

desc_df = spark.sql("select item_code, warehouse_facility_id, description, item_category_description from prod_bronze.lineage_product_code_key")
df = desc_df.toPandas()

# COMMAND ----------

assert df.shape == df.drop_duplicates().shape

# COMMAND ----------

spark.read\
    .format("csv")\
    .option("header", "true")\
    .load('/FileStore/shared_uploads/ameredith@parsyl.com/Products.csv')\
    .createOrReplaceTempView('lineage_products')

# COMMAND ----------

word_freqs = spark.sql("""
    with corpus as (
      select explode(split(lower(long_name) || " " || lower(ingredients_english), '\\\W+')) as term from lineage_products
    ), term_freq as (
      select term, count(*) as freq from corpus group by term
    )
    select * from term_freq where length(term) > 1 and freq > 1 order by freq desc
""").toPandas()

words_by_init = {}
for word in word_freqs['term'].tolist():
    if not isinstance(word, str):
        continue
    word = word.lower()
    init = word[0]
    if init not in words_by_init:
        words_by_init[init] = []
    words_by_init[init].append(word)
    
def get_frequencies(terms):
    return word_freqs[word_freqs['term'].isin(terms)]

def freq_for(freqs, term):
    lst = freqs['freq'][freqs['term'] == term].tolist()
    if len(lst) > 0:
        return lst[0]
    return 0

def sort_by_freq(terms):
    freqs = get_frequencies(terms)
    return sorted(terms, key = lambda t: freq_for(freqs, t), reverse=True)

def contains_all(superset, subset):
    for elem in subset:
        if elem not in superset:
            return False
    return True

special_cases = {
    'ang': 'angus',
    'bf': 'beef',
    'bnls': 'boneless',
    'ckn': 'chicken',
    'fz': 'frozen',
    'lb': 'pound',
    'oz': 'ounce',
    'sknls': 'skinless',
    'tndln': 'tenderloin',
    'pza':'pizza'
}

# Split words that are run together without spaces but have capitalization to indicate word breaks.
# E.g., ChesPza = Ches Pza
def split_runons(tok):
    # Only want words with mixed capitalization. 
    if bool(re.search(r'[A-Z][a-z]', tok)):
        return re.findall(r'([A-Z][a-z]*)',tok)
    else:
        return [tok]
        

# Gets the closest word (or phrase) in the dictionary to a possibly-abbreviated word.
def closest_words(tok):
    if len(tok) == 0:
        return []

    tok = tok.lower()
    if not tok[0].isalpha():
        return []
    
    tok = re.sub(r'[^a-z]+', '', tok)
    if len(tok) == 0:
        return []
    
    if tok in special_cases:
        return [special_cases[tok]]
    # TODO: Add special cases, e.g. "xl" -> ['extra', 'large']

    # Find the slice of words in the dictionary that share an initial letter with this token.
    # This assumes that abbreviations always start with the first letter of the word they abbreviate.
    candidates = words_by_init[tok[0]]

    # If token is in the dictionary, return it.
    if tok in candidates:
        return [tok]

    # Filter candidates to top 10 by edit distance.
    candidates_with_edit_dist = [
        (candidate, edit_distance(candidate, tok))
        for candidate in candidates
        if contains_all(candidate, tok) and edit_distance(candidate, tok) <= len(tok)/2
    ]
    edit_sorted_candidates = sorted(candidates_with_edit_dist, key = lambda x: x[1])[:10]
    candidates = [candidate[0] for candidate in edit_sorted_candidates]
    
    if len(candidates) == 0:
        return []
    
    # Of the remaining candidates, select the one with the highest frequency of occurrence.
    candidates = sort_by_freq(candidates)
    if len(candidates) == 0:
        return [tok]
    
    return candidates[0:1]

def flatten(l):
    return [item for sublist in l for item in sublist]

def clean_description(name):
    toks = [split_runons(tok) for tok in nltk.word_tokenize(name)]
    toks = flatten(toks)
    return " ".join([" ".join(closest_words(tok)) for tok in toks])

# COMMAND ----------

cat_nlp = [nlp(cat) for cat in cat_long]

# COMMAND ----------

def classify(desc):
    doc = nlp(desc)
    scores = sorted([doc.similarity(c) for c in cat_nlp], reverse=True)
    sorted_cats = sorted(cat_nlp, key=lambda c: doc.similarity(c), reverse=True)
    return sorted_cats[0][0].text,scores[0]

# COMMAND ----------

print(df.shape)

# COMMAND ----------

 # for i in range(0, 100):
#     debug_entry(i)
df.fillna('',inplace=True)
df['product_description__c'] = df.apply(lambda row: clean_description(row.description + " "+ row.item_category_description), axis=1)
df['commodity'] = df.apply(lambda row: classify(row.product_description__c), axis=1)
df['score'] = df.commodity.apply(lambda x: x[1])
df['commodity'] = df.commodity.apply(lambda x: x[0])

# COMMAND ----------

df.to_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/inventory_alllabels_v2.csv", index=False)

# COMMAND ----------

import pandas as pd
df = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/inventory_alllabels_v2.csv")

# COMMAND ----------

df.score.hist()

# COMMAND ----------

df_best = df[df.score>0.8].copy()
print(df_best.shape)
#df_best.to_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/inventory_toplabels.csv", index=False)

# COMMAND ----------

print(f"Fraction of dataset with label = {df_best.shape[0]/df.shape[0]}")

# COMMAND ----------

df_best.sample(50)

# COMMAND ----------

df_best.commodity.value_counts()

# COMMAND ----------

df_best[df_best.commodity=='eggs']

# COMMAND ----------

df.commodity.value_counts()

# COMMAND ----------

df = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/inventory_alllabels_v2.csv")

# COMMAND ----------

# MAGIC %md ## Create label-studio JSON

# COMMAND ----------

df_tolabel = df.sample(1000, random_state=20)
df_tolabel.shape

# COMMAND ----------

df_tolabel.head()

# COMMAND ----------

df_tolabel.commodity.value_counts()

# COMMAND ----------

df_tolabel['description'] = df_tolabel.description.str.replace('"','')
df_tolabel['description'] = df_tolabel.description.str.replace("'",'')
df_tolabel['item_cateogry_description'] = df_tolabel.item_category_description.str.replace('"','')
df_tolabel['item_category_description'] = df_tolabel.item_category_description.str.replace("'",'')

# COMMAND ----------

label_json = []
for row in df_tolabel.iterrows():
    json_i = {
        "data": {
            "description" : str(row[1]['description']) + ' ' + str(row[1]['item_category_description']),
            "ref_id": row[1]["item_code"] 
            },
        "predictions": [{
            "result": [{
                "from_name":"commodity",
                "to_name":"product_description",
                "type":"choices",
                "readonly":False,
                "hidden":False,
                "value": {
                    "choices": [row[1]["commodity"]]
                }
            }],
            "score": row[1]["score"]
        }]
    }
    label_json.append(json_i)

# COMMAND ----------

len(label_json)

# COMMAND ----------

import json
json_object = json.dumps(label_json,indent=4)
with open("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/to_label_v2.json","w") as out:
    out.write(json_object)

# COMMAND ----------



# COMMAND ----------

# MAGIC %md ## Labels from label-studio
# MAGIC Use to understand error rates. Keep in mind this is for scores < .8, so actual error rate would be much lower.

# COMMAND ----------

df_labeled = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/project_2_at_2022_10_06_21_29_eb74d05f.csv")

# COMMAND ----------

# MAGIC %md # Label accuracy

# COMMAND ----------

df_tolabel['merge_column'] = df_tolabel['description'].astype(str) + ' ' + df['item_category_description'].astype(str)
df_labeled = df_labeled.merge(df_tolabel,left_on=['description','ref_id'],right_on=['merge_column','item_code'],how='left')
print(df_labeled.shape)

# COMMAND ----------

df_labeled

# COMMAND ----------

print(f"Fraction that I wasn't able to label = {df_labeled[df_labeled.commodity_x=='unknown'].shape[0]/df_labeled.shape[0]}")
print(f"Fraction that were incorrectly labeled = {df_labeled[df_labeled.commodity_x!=df_labeled.commodity_y].shape[0]/df_labeled.shape[0]}")
print(f"Average score of incorrectly labeled products = {df_labeled[df_labeled.commodity_x!=df_labeled.commodity_y].score.mean()}")
print(f"Average score of correctly labeled products = {df_labeled[df_labeled.commodity_x==df_labeled.commodity_y].score.mean()}")
print(f"Average score of unlabeled products = {df_labeled[df_labeled.commodity_x=='unknown'].score.mean()}")

# COMMAND ----------

df_labeled.score.hist()

# COMMAND ----------

accuracy = []
completeness = []
scores = np.linspace(0.2,0.8,7)
for i in scores:
    temp = df_labeled[df_labeled.score>i].copy()
    if len(temp)>0:
        accuracy.append(temp[temp.commodity_x==temp.commodity_y].shape[0]/temp.shape[0])
        completeness.append(temp.shape[0]/df_labeled.shape[0])
    

# COMMAND ----------

fig,ax = plt.subplots(figsize=(10,5))
plt.plot(scores,accuracy,label='accuracy')
plt.plot(scores,completeness,label='completeness')
plt.xlabel("Match Score")
plt.legend()

# COMMAND ----------


