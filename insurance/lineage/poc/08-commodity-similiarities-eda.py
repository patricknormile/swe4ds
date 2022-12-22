# Databricks notebook source
# MAGIC %md # Clean products then similarities for categories
# MAGIC Based on Andrew Meredith's Hack Day Project <br>
# MAGIC 
# MAGIC The goal of this is to build a reference table to classify certain goods in common categories so you may compare warehouse customers that deal with similar goods. <br>
# MAGIC The strategy in this section is to clean the descriptions by looking for the word in a general list of products that has the nearest replacement distance to the abbreviated word. Then the category that is most similar to the cleaned product description is assigned.
# MAGIC 
# MAGIC This uses spaCy's English Language model 'en_core_web_sm'

# COMMAND ----------

import spacy
import pandas as pd
import re
import nltk
nltk.download('punkt')
from nltk.metrics.distance import edit_distance
import sys
import os
import re
sys.path.append(os.path.abspath('../../../shared'))
from dbenv import db_name, project_dir, public_dir
lineage_project_dir = public_dir('lineage')
lineage_project_dir_spark = lineage_project_dir.replace('/dbfs','dbfs:')

# COMMAND ----------

# MAGIC %sh
# MAGIC pip install "https://github.com/explosion/spacy-models/releases/download/en_core_web_lg-3.2.0/en_core_web_lg-3.2.0.tar.gz"

# COMMAND ----------

nlp = spacy.load('en_core_web_lg')

desc_df = spark.sql("select distinct warehouse_customer_name, product_description from prod_bronze.lineage_inventory")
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

# COMMAND ----------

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

cat_names = [
    'pasta',
    'eggs',
    'bread donut cookies rolls',
    'beef cow',
    'pork pig',
    'poultry turkey chicken',
    'fruits apple orange pear',
    'vegetables peas carrot',
    'mushrooms',
    'produce',
    'fish',
    'shellfish',
    'seafood',
    'dairy milk yogurt cheese',
    'frozen',
    'durable paper boxes cardboard plates cutlery',
    'beverage coffee tea juice',
    'refrigerated cold',
    'sweets chocolate candy',
    'meals',
    'pizza'
]

cat_nlp = [nlp(cat) for cat in cat_names]

# COMMAND ----------

def classify(desc):
    doc = nlp(desc)
    scores = sorted([doc.similarity(c) for c in cat_nlp], reverse=True)
    sorted_cats = sorted(cat_nlp, key=lambda c: doc.similarity(c), reverse=True)
    return sorted_cats[0][0].text,scores[0]

# for i in range(0, 100):
#     debug_entry(i)
df['product_description__c'] = df.apply(lambda row: clean_description(row.product_description ), axis=1)
df['commodity'] = df.apply(lambda row: classify(row.product_description__c), axis=1)
df['score'] = df.commodity.apply(lambda x: x[1])
df['commodity'] = df.commodity.apply(lambda x: x[0])

# COMMAND ----------

def debug_entry(i):
    orig = df.product_description.loc[i] #+ " " + df.warehouse_customer_name.loc[i]
    toks = [split_runons(tok) for tok in nltk.word_tokenize(orig)]
    cleaned = clean_description(orig)
    doc = nlp(cleaned)
    scores = sorted([doc.similarity(c) for c in cat_nlp], reverse=True)
    sorted_cats = sorted(cat_nlp, key=lambda c: doc.similarity(c), reverse=True)
    print(f"=== {orig}\n\tTokens:]\t{toks}\n\tCleaned:\t{cleaned}\n\tCategory:\t{sorted_cats}\n\tScores:\t{scores}")
    return

debug_entry(31577)

# COMMAND ----------

df[df.product_description.str.contains(r'[A-Z][a-z]')]

# COMMAND ----------

df.score.hist(bins=20)

# COMMAND ----------

# MAGIC %md ## With or without company name?
# MAGIC Which results in a better distribution of match scores? <br>
# MAGIC The difference appears to be minimal. With the company name performs marginally better (0.02 difference in median score)

# COMMAND ----------

#without company name
df['product_description__c'] = df.apply(lambda row: clean_description(row.product_description ), axis=1)
df['commodity'] = df.apply(lambda row: classify(row.product_description__c), axis=1)
df['score'] = df.commodity.apply(lambda x: x[1])
df['commodity'] = df.commodity.apply(lambda x: x[0])

# COMMAND ----------

df.score.hist(bins=20)

# COMMAND ----------

df.score.describe()

# COMMAND ----------

#with company name
df_cn = df.copy()
df_cn['product_description__c'] = df_cn.apply(lambda row: clean_description(row.product_description+' '+row.warehouse_customer_name ), axis=1)
df_cn['commodity'] = df_cn.apply(lambda row: classify(row.product_description__c), axis=1)
df_cn['score'] = df_cn.commodity.apply(lambda x: x[1])
df_cn['commodity'] = df_cn.commodity.apply(lambda x: x[0])

# COMMAND ----------

df_cn.score.hist(bins=20)

# COMMAND ----------

df_cn.score.describe()

# COMMAND ----------

# MAGIC %md ## Categories
# MAGIC How should we break up the categories? Is specific better or big groups better? <br>
# MAGIC Should we focus on categories based on the taxonomy or limit it to how we will assign risk (for example, type of meat doesn't matter for the risk).

# COMMAND ----------



# COMMAND ----------

#most specific
cat_names = [
    'seafood fish shellfish shrimp mollusk crustacean',
    'beef cow veal bison',
    'lamb sheep mutton',
    'pork pig',
    'venison deer',
    'poultry chicken turkey duck qauil',
    'processed ham sausage bacon cured jerky deli prosciutto',
    'eggs shell',
    'dairy butter milk cheese yogurt cream',
    'avocado kiwi watermelon', #high etheylene sensitivity
    'banana canteloupe grape mango melon papaya peach pear plum', #ethylene sensitive fruit
    'blackberry blueberry berry cherry cranberry grapefruit lemon lime nectarine orange pineapple raspberry strawberry tangerine', #not ethylene sensitive fruit
    'apple apricot pineapple', #ethylene producing and not sensitive fruit
    'beets broccoli cabbage carrot cauliflower bean leek lettuce potato pumpkin squash', #ethylene sensitive veg
    'tomato', #not ethylene sensitive veg
    'sweets candy chocolate',
    'meals ready sandwich dip pizza',
    'processed dried canned nuts herbs',
    'beverage coffee tea juice alcohol',
    'durable paper plastic boxes cardboard plates cutlery',
    'bread donut cookies rolls'
]


# COMMAND ----------

#tokenize each category and plot
def word_vectors(c):
    toks = nltk.word_tokenize(c)
    vecs = {}
    for t in toks:
        vecs[t] = nlp(t).vector
    return vecs

vectors = [word_vectors(c) for c in cat_names]

# COMMAND ----------

from sklearn.manifold import TSNE
def tsne_plot(cat_names):
    "Creates a TSNE model and plots it"
    labels = []
    tokens = []
    
    all_vecs = flatten(vectors):
        tokens.append(model[word])
        labels.append(word)
    
    tsne_model = TSNE(perplexity=40, n_components=2, init='pca', n_iter=2500, random_state=23)
    new_values = tsne_model.fit_transform(tokens)

    x = []
    y = []
    for value in new_values:
        x.append(value[0])
        y.append(value[1])
        
    plt.figure(figsize=(16, 16)) 
    for i in range(len(x)):
        plt.scatter(x[i],y[i])
        plt.annotate(labels[i],
                     xy=(x[i], y[i]),
                     xytext=(5, 2),
                     textcoords='offset points',
                     ha='right',
                     va='bottom')
    plt.show()

# COMMAND ----------



# COMMAND ----------



# COMMAND ----------



# COMMAND ----------

# MAGIC %md # Brainstorm ideas
# MAGIC - Create lists of common abbreviations and their truue meanings.
# MAGIC - Use companies that only do 1 type of food to auto generate labels. Iteratively add more labels by looking for similar descriptions to those in the known company.
# MAGIC   - Put into a pretrained transformer. Could also use the wikipedia entries for each company as context to also feed into transformer. Tune attention to the actual product description.
# MAGIC - Find a complete list of foods with categories. Look for most similar food in the list and then look up that food's category.
# MAGIC - Do some initial filtering by temperature. We're only truly interested in the fresh / refrigerated goods. Might simplify problem.
# MAGIC - Categorize into large categories (meat, fish, fruit, veg) then try to split those categories farther.

# COMMAND ----------

# MAGIC %md # Total Similarities
# MAGIC Use the list of branded foods from https://fdc.nal.usda.gov/fdc-app.html#/ to look for the product description that is the most similar. No cleaning first.

# COMMAND ----------

#%sh gunzip /dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/branded_food_csv-1.gz

# COMMAND ----------

foods=pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/branded_food_csv-1")
food_short = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/food.csv")

# COMMAND ----------

print(foods.shape)
print(food_short.shape)

# COMMAND ----------

foods = foods.merge(food_short,on='fdc_id',how='inner')
foods.dropna(subset=['branded_food_category','description'],how='any',inplace=True)
foods['brand_owner'] = foods.brand_owner.fillna('')
#Clean up the text
foods['description__c'] = foods.description.apply(lambda x: re.sub(r'[^a-z0-9\s]+', ' ', x.lower()))
foods['category__c'] = foods.branded_food_category.apply(lambda x: re.sub(r'[^a-z0-9\s]+', ' ', x.lower()))
foods['brand_owner__c'] = foods.brand_owner.apply(lambda x: re.sub(r'[^a-z0-9\s]+', ' ', x.lower()))
foods.drop_duplicates(subset=['description__c','category__c'],inplace=True)
print(foods.shape)

# COMMAND ----------

df['product_description__c'] = df.product_description.apply(lambda x: re.sub(r'[^a-z0-9\s]+', ' ', x.lower()))
df['warehouse_customer_name__c'] = df.warehouse_customer_name.apply(lambda x: re.sub(r'[^a-z0-9\s]+', ' ', x.lower()))
df.shape

# COMMAND ----------

#Are there foods that have the same description but a different category?
#Clearly, I'll need to clean this later.
print(len(foods.description__c.unique()))
print(foods[foods.duplicated(subset=['description__c'],keep=False)].shape)
print(foods[foods.duplicated(subset=['description__c','category__c'],keep=False)].shape)

# COMMAND ----------

foods.category__c.value_counts()

# COMMAND ----------

len(foods.brand_owner.unique())

# COMMAND ----------

# MAGIC %md ## Vector similarities

# COMMAND ----------

 #Unique list of food desciptions
# Time consuming, took 50 min. Only run if changed anything in section above.
import pickle
run=False
if run == True:
    foods_nlp = [nlp(x) for x in foods.description__c.unique()]
    print(len(foods_nlp))
    pickle.dump(foods_nlp, open("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/branded_foods_nlp.pkl",'wb'))

# COMMAND ----------

"""foods_nlp_df = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/branded_foods_nlp.pkl")
foods_nlp = [' '.join(foods_nlp_df.iloc[i,:].dropna().values) for i in range(foods_nlp_df.shape[0])]"""

# COMMAND ----------

#Find the product name that is closest to each Lineage product description
def classify(desc):
    doc = nlp(desc)
    scores = sorted([doc.similarity(c) for c in foods_nlp], reverse=True)
    sorted_foods = sorted(foods_nlp, key=lambda c: doc.similarity(c), reverse=True)
    return sorted_foods[0][0].text,scores[0]

# COMMAND ----------

# TO DO: Condense categories so that we're not getting this category duplication. For now, I'm just interested in how well the matching works.
foods_dedup = foods.drop_duplicates(subset=['description__c'])

# COMMAND ----------

df_samp = df.sample(100).copy()
df_samp['commodity'] = df_samp.apply(lambda row: classify(row.product_description__c), axis=1)
df_samp['score'] = df_samp.commodity.apply(lambda x: x[1])
df_samp['commodity'] = df_samp.commodity.apply(lambda x: x[0])
df_samp = df_samp.merge(foods_dedup,left_on='commodity',right_on='description__c',how='inner')

# COMMAND ----------

df_samp[['warehouse_customer_name','product_description','product_description__c','commodity', 'category__c']]

# COMMAND ----------

# MAGIC %md Similarity seems to just be pulling one word products from the list. This is also probably not working because a lot of the lineage product descritptions aren't real words. Lets try edit distance instead.

# COMMAND ----------

# MAGIC %md ## Edit distance

# COMMAND ----------

def classify_edit_dist(desc, candidates, thresh = 20):
    #Select best candidate by edit distance
    candidates_with_edit_dist = [
        (candidate, edit_distance(candidate, desc))
        for candidate in candidates]
    edit_sorted_candidates = sorted(candidates_with_edit_dist, key = lambda x: x[1])
    
    if len(edit_sorted_candidates) == 0:
        return None
    if edit_sorted_candidates[0][1] > thresh:
        return None

    return edit_sorted_candidates[0][0]

# COMMAND ----------

df_test = df.sample(100)

# COMMAND ----------

# Assign companies to the dataset
companies = foods[foods.brand_owner__c!=''].brand_owner__c.unique()
df_companies = df_test.drop_duplicates(subset=['warehouse_customer_name__c'])[['warehouse_customer_name__c']]
df_companies['matched_company'] = df_companies.warehouse_customer_name__c.apply(lambda x: classify_edit_dist(x,companies, thresh=5))

# COMMAND ----------

# Time to do company matching for full dataset in hours
(9.12/59)*1012/60

# COMMAND ----------

df_test = df_test.merge(df_companies,on='warehouse_customer_name__c',how='left')
print(f"Fraction of results with a company = {df_test.dropna(subset=['matched_company']).shape[0]/df_test.shape[0]}")

# COMMAND ----------

df_test['commodity'] = None
for row in df_test.iterrows():
    if row[1].matched_company:
        food_desc = foods[foods.brand_owner__c==row[1].matched_company].description__c.unique()
    else:
        food_desc = foods.description__c.unique()
    df_test.iloc[row[0]]['commodity'] = classify_edit_dist(row[1].product_description__c,food_desc)

# COMMAND ----------

# Estimate for full dataset in days
(4.19/100)*46909/24

# COMMAND ----------

df_test[['warehouse_customer_name','product_description','product_description__c','matched_company','commodity']].sample(20)

# COMMAND ----------

df_test.to_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/inventory_cats_editdistance.csv",index=False)

# COMMAND ----------

# MAGIC %md This worked really well, except for the foam boxes (not in the dataet). But it took soooo long. 30 minutes for 5. For the total dataset, that would be 3 years of compute time. <br>
# MAGIC Tried first finding the company and then looking within that company. First of all, some of the companies mismatch, which leads to no matches. Second, some of these are just sooo off. I think there's less emphasis on key words here. The category word vec similarity approach is far more successful imo. Plus it is dramatically faster. This would require parallelization to run.

# COMMAND ----------

print(f"Fraction with a company match = {df_test.dropna(subset=['matched_company']).shape[0]/df_test.shape[0]}")
print(f"Fraction with a commodity match = {df_test.dropna(subset=['commodity']).shape[0]/df_test.shape[0]}")

# COMMAND ----------


