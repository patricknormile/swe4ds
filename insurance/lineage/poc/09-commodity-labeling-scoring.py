# Databricks notebook source
# MAGIC %md # Generate Categories
# MAGIC Start with a broader commodity classification to keep the problem simple.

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
# MAGIC <br>
# MAGIC Then randomly generate some other goods to label by hand.

# COMMAND ----------

inventory = sqlContext.sql("select * from prod_bronze.lineage_inventory").cache()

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

desc_df = spark.sql("select distinct warehouse_customer_name, product_description, product_code from prod_bronze.lineage_inventory")
df = desc_df.toPandas()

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



# for i in range(0, 100):
#     debug_entry(i)
df['product_description__c'] = df.apply(lambda row: clean_description(row.product_description + " "+ row.warehouse_customer_name), axis=1)
df['commodity'] = df.apply(lambda row: classify(row.product_description__c), axis=1)
df['score'] = df.commodity.apply(lambda x: x[1])
df['commodity'] = df.commodity.apply(lambda x: x[0])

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

#df.to_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/inventory_alllabels.csv", index=False)

# COMMAND ----------

# MAGIC %md ## Create label-studio JSON

# COMMAND ----------

df_tolabel = df[df.score<=0.8].copy()
df_tolabel.shape

# COMMAND ----------

label_json = []
for row in df_tolabel.iterrows():
    json_i = {
        "data": {
            "description" : row[1]['product_description__c'],
            "ref_id": row[1]["product_code"]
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

""""import json
json_object = json.dumps(label_json,indent=4)
with open("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/to_label.json","w") as out:
    out.write(json_object)""""

# COMMAND ----------

# MAGIC %md ## Labels from label-studio
# MAGIC Use to understand error rates. Keep in mind this is for scores < .8, so actual error rate would be much lower.

# COMMAND ----------

df = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/inventory_alllabels.csv")
df_best=pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/inventory_toplabels.csv")
df_labeled = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/transformer/project_1_at_2022_09_14_18_38_c0e3a543.csv")

# COMMAND ----------

# MAGIC %md ## High Score labels
# MAGIC Look at a sample to get their accuracy:

# COMMAND ----------

labels_high = df_best.sample(20,random_state=29)
labels_high

# COMMAND ----------

#Correct the labels
labels_high['commodity'] = ['meat',
 'processed',
 'meat',
 'meat',
 'meat',
 'meat',
 'meat',
 'processed',
 'processed',
 'meat',
 'meat',
 'processed',
 'processed',
 'processed',
 'processed',
 'processed',
 'meat',
 'processed',
 'dairy',
 'processed']

# COMMAND ----------

labels_high = labels_high[['product_description__c','product_code','commodity']]
labels_high.columns = ['description','ref_id','commodity']

# COMMAND ----------

# MAGIC %md # Label accuracy

# COMMAND ----------

df_labeled = pd.concat([df_labeled[['description','ref_id','commodity']],labels_high])
df_labeled.shape

# COMMAND ----------

df_labeled = df_labeled.merge(df,left_on=['description','ref_id'],right_on=['product_description__c','product_code'],how='left')
print(df_labeled.shape)

# COMMAND ----------

print(f"Fraction that I wasn't able to label = {df_labeled[df_labeled.commodity_x.isna()].shape[0]/df_labeled.shape[0]}")
print(f"Fraction that were incorrectly labeled = {df_labeled[df_labeled.commodity_x!=df_labeled.commodity_y].shape[0]/df_labeled.shape[0]}")
print(f"Average score of incorrectly labeled products = {df_labeled[df_labeled.commodity_x!=df_labeled.commodity_y].score.mean()}")
print(f"Average score of correctly labeled products = {df_labeled[df_labeled.commodity_x==df_labeled.commodity_y].score.mean()}")
print(f"Average score of unlabeled products = {df_labeled[df_labeled.commodity_x.isna()].score.mean()}")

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

# MAGIC %md #Subcategories
# MAGIC Create further granularity for different kinds of fruit, etc. <br>
# MAGIC In general, this additional granularity isn't going super great. A lot of times there are mixes of fruits, processed products with fruit names, etc. Plus you add in the error of incorrectly identified vegetables from the first step. <br>
# MAGIC Also the list of vegetables is pretty incomplete. Added a few to help. <br>
# MAGIC I think part of the problem is if the words in the food category are too spread out in vector space, then the average of them doesn't actually describe the category any more. I think this is the fundamental limitation of this technique.

# COMMAND ----------

produce_cats = ['apple cortland mcintosh','apricot','avocado','banana','bean', 'beet', 'blackberry','blueberry','broccoli','cabbage','cantaloupe','carrot','cauliflower',
             'celery','cherry','corn','cranberry','cucumber','eggplant','herbs','garlic','ginger','grapefruit','grape','honeydew','kale chard','kiwi kiwifruit','lemon','lettuce bibb boston butter romaine','leek','lime','mango','melon','nectarine','okra','onion','orange','papaya','pea','peach','pear bartlett beurre bosc comice', 'pepper','pineapple','plum','pomegranate','potato','shallot','spinach','rhubarb','raspberry','pumpkin','squash zucchini','strawberry','tangerine','tomato','watermelon','yucca cassava']
produce_cats_nlp = [nlp(cat) for cat in produce_cats]

# COMMAND ----------

def classify_produce(desc):
    doc = nlp(desc)
    scores = sorted([doc.similarity(c) for c in produce_cats_nlp], reverse=True)
    sorted_cats = sorted(produce_cats_nlp, key=lambda c: doc.similarity(c), reverse=True)
    return sorted_cats[0][0].text,scores[0]

# COMMAND ----------

produce = df[(df.commodity.isin(['fruit','vegetable'])) & (df.score>=0.55)].copy()
produce['produce_commodity'] = produce.apply(lambda row: classify_produce(row.product_description__c), axis=1)
produce['produce_score'] = produce.produce_commodity.apply(lambda x: x[1])
produce['produce_commodity'] = produce.produce_commodity.apply(lambda x: x[0])

# COMMAND ----------

produce.produce_score.hist(bins=20)

# COMMAND ----------

produce.produce_commodity.value_counts()

# COMMAND ----------

produce.sample(20)

# COMMAND ----------

# MAGIC %md # Food science info
# MAGIC - Max temps for meat and dairy and eggs are all 5 deg C. Max temps per USDA vary slightly. Min temps are all just below freezing (most are -1.1 through -3 deg C).
# MAGIC - Milk, yogurt, and processed cheese has a slightly higher max temp of 7 deg but not significant.
# MAGIC - Hard cheese is exempt
# MAGIC - Ice cream max temp = -17C, min temp = -29C. Same as frozen butter so basically same for all frozen dairy.
# MAGIC - Seafood: frozen all have max temp = -17C, Fresh fish max temp = 5C, can be outside zone for 2 hrs or 1 hr if external temp above 90 def F.
# MAGIC - Produce is the most complicated. Lots of different temps for different fruits.

# COMMAND ----------

 produce_temps = {'apple cortland mcintosh':[-1,4],
                  'apricot':[0,0],
                  'avocado':[4,13],
                  'banana':[13,14],
                  'bean':[4,7],
                  'beet':[0,0],
                  'blackberry':[-.6,0],
                  'blueberry':[-.6,0],
                  'broccoli':[0,0],
                  'cabbage':[0,0],
                  'cantaloupe':[2,5],
                  'carrot':[0,0],
                  'cauliflower':[0,0],
                  'celery':[],
                  'cherry':[-1,0],
                  'corn': [0,0],
                  'cranberry': [2,4],
                  'cucumber':[],
                  'eggplant':[],
                  'herbs':[],
                  'garlic':[0,1],
                  'ginger':[12,14],
                  'grapefruit':[10,16],
                  'grape':[-.5,0],
                  'honeydew':[7,10],
                  'kale chard':[0,0],
                  'kiwi kiwifruit':[0,0],
                  'lemon':[7,13],
                  'lettuce bibb boston butter romaine':[0,0],
                  'leek':[0,0],
                  'lime':[9,10],
                  'mango':[13,13],
                  'melon':[7,10],
                  'nectarine':[-.6,0],
                  'okra':[],
                  'onion':[0,0],
                  'orange':[0,9],
                  'papaya':[10,10],
                  'pea':[4,7],
                  'peach':[-.6,0],
                  'pear bartlett beurre bosc comice':[0,0],
                  'pepper':[],
                  'pineapple':[7,13],
                  'plum':[0,0],
                  'pomegranate':[0,5],
                  'potato':[4,21],
                  'shallot':[0,0],
                  'spinach':[0,0],
                  'rhubarb':[],
                  'raspberry':[0,0],
                  'pumpkin':[10,13],
                  'squash zucchini':[5,10],
                  'strawberry':[0,0],
                  'tangerine':[0,4],
                  'tomato':[7,10],
                  'watermelon':[10,16],
                  'yucca cassava':[0,5]}

# COMMAND ----------

# MAGIC %md # Examples

# COMMAND ----------

import math
def count_notnull(x):
    if pd.isna(x):
        return 0
    else: 
        return 1
count_notnull = f.udf(count_notnull)

def sum_notnull(x):
    if pd.isna(x):
        return 0
    else:
        return x
sum_notnull = f.udf(sum_notnull)

inventory = sqlContext.sql("select * from prod_bronze.lineage_inventory")
inv_clean = (inventory
                 .filter((col("shipped_datetime")>='2021-01-01') & (col("shipped_datetime")<'2022-01-01'))
                .withColumn("num_notnull",
                           (count_notnull(col("front_temperature")) + count_notnull(col("middle_temperature")) + count_notnull(col("back_temperature"))))
                .withColumn("temp_sum",
                           (sum_notnull(col("front_temperature"))+sum_notnull(col("middle_temperature"))+sum_notnull(col("back_temperature"))))
                .withColumn("average_temperature",
                           f.when((col("average_temperature").isNull() & (col("num_notnull") > 0)), col("temp_sum")/col("num_notnull"))
                            .otherwise(col("average_temperature"))))
inv_goods = (inv_clean
                .groupby("product_code","product_description","warehouse_customer_name")
                .agg(
                    f.sum("quantity").alias("quantity"),
                    f.expr('percentile(average_temperature, 0.5)').alias("avg_temp"),
                    f.count(col("average_temperature")).alias("num_temps"),
                    f.count("*").alias("num_records"))
                .withColumn('storage_class',
                    f.when(col('avg_temp') < lit(0), lit('ultra cold'))
                    .when(col('avg_temp') < lit(32), lit('frozen'))
                    .when(col('avg_temp') < lit(41), lit('fresh'))
                    .when(col('avg_temp') >= lit(41), lit('not refrigerated'))
                    .otherwise(lit('no_temp')))).cache()

# COMMAND ----------

#Assume cut off where accuracy and completeness trade off. 
df_cutoff = df.copy()
df_cutoff.loc[df_cutoff.score<0.55,'commodity'] = None


# COMMAND ----------

def cust_commodity(customer):
    inventory_sample = (inv_goods.filter(col("warehouse_customer_name").like(customer))).toPandas()
    df_cust = inventory_sample.merge(df_cutoff,on=['product_code','warehouse_customer_name','product_description'],how='left')
    assert inventory_sample.shape[0] == df_cust.shape[0]
    commodity_group = (df_cust.groupby(["commodity","product_description","product_description__c","storage_class"])
          .quantity
          .sum()
          .reset_index()
          .sort_values("quantity",ascending=False))
    if commodity_group.shape[0]>20:
        print(commodity_group.head(20))
    else:
        print(commodity_group)
                       
                        

# COMMAND ----------

inventory.filter(col("warehouse_customer_name").like("Tyson%")).select("warehouse_customer_name").distinct().display()

# COMMAND ----------

cust_commodity("Jasper Wyman%")

# COMMAND ----------

cust_commodity("Tyson%")

# COMMAND ----------


