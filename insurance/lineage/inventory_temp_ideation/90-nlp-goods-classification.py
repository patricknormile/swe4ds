# Databricks notebook source
# MAGIC %md # Based on Andrew Meredith's Hack Day Project
# MAGIC 
# MAGIC The goal of this is to build a reference table to classify certain goods in common categories so you may compare warehouse customers that deal with similar goods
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

def clean_description(name):
    return " ".join([" ".join(closest_words(tok)) for tok in nltk.word_tokenize(name)])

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
    sorted_cats = sorted(cat_nlp, key=lambda c: doc.similarity(c), reverse=True)
    return sorted_cats[0][0].text

def debug_entry(i):
    orig = df.product_description[i] + " " + df.warehouse_customer_name[i]
    cleaned = clean_description(orig)
    category = classify(cleaned)
    print(f"=== {orig}\n\tCleaned:\t{cleaned}\n\tCategory:\t{category}")

# for i in range(0, 100):
#     debug_entry(i)

df['commodity'] = df.apply(lambda row: classify(clean_description(row.product_description + " " + row.warehouse_customer_name)), axis=1)

# COMMAND ----------

(
    spark
    .createDataFrame(df)
    .write
    .format('delta')
    .option('header','true')
    .mode('overwrite')
    .save(os.path.join(lineage_project_dir_spark,'commodity_df'))
)
