# Databricks notebook source
# MAGIC %md # POC Version
# MAGIC Use initial Lineage data dump inventory table to create a mock up of what the final verison will be like. Will replace with the phase 1 table when we have the shipment data from Lineage.

# COMMAND ----------

# MAGIC %md # Use vector similarities for POC
# MAGIC Steps to generate commodity category: <br>
# MAGIC - Clean abbreviations by selecting the word from a corpus of product descriptions that has the shortest string edit distance to the abbreviation.
# MAGIC - Calculate vector similarity between cleaned product description and each commodity category. Select category with the highest similarity score.
# MAGIC - Produce prod-bronze table with one commodity category per unique combo of product_description and warehouse_customer_name. Includes vector similarity score for commodity category.
# MAGIC - Based on notebook poc/09-commodity-labeling-scoring, label accuracy section plot, I recommend to cut off the similarities at 0.55 for best trade-off between completeness and accuracy. But all product_description - warehouse_customer_name pairs are included in the prod-bronze table so that this can be tuned more adaptively.

# COMMAND ----------

# %pip install nltk spacy

# COMMAND ----------

# MAGIC %run "./lineage-config"

# COMMAND ----------

# MAGIC %md ## Commodities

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

# MAGIC %sh
# MAGIC pip install "https://github.com/explosion/spacy-models/releases/download/en_core_web_lg-3.2.0/en_core_web_lg-3.2.0.tar.gz"

# COMMAND ----------

import spacy
import nltk
from nltk.metrics.distance import edit_distance

nltk.download('punkt', download_dir='/dbfs/databricks/nltk_data')
nlp = spacy.load('en_core_web_lg')
df = spark.sql("select distinct product_description,warehouse_customer_name from prod_bronze.lineage_inventory")

# COMMAND ----------

spark.read\
    .format("csv")\
    .option("header", "true")\
    .load('/FileStore/shared_uploads/ameredith@parsyl.com/Products.csv')\
    .createOrReplaceTempView('lineage_products')

# COMMAND ----------

# MAGIC %md ## Clean abbreviations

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

clean_desc_spark = udf(clean_description)

# COMMAND ----------

cat_nlp = [nlp(cat) for cat in cat_long]

def classify(desc):
    doc = nlp(desc)
    scores = sorted([doc.similarity(c) for c in cat_nlp], reverse=True)
    sorted_cats = sorted(cat_nlp, key=lambda c: doc.similarity(c), reverse=True)
    return [sorted_cats[0][0].text,scores[0]]



schema = StructType([
    StructField("commodity", StringType()),
    StructField("score", FloatType())
])
classify_spark = udf(lambda s: classify(s), schema)

# COMMAND ----------

# MAGIC %md ## Assign best commodity

# COMMAND ----------

df_clean = (df
               .fillna("")
               .select("product_description", 
                       "warehouse_customer_name", 
                       f.concat_ws(" ",col("product_description"),col("warehouse_customer_name")).alias("long_description"))
               .withColumn("product_description_cleaned", clean_desc_spark(col("long_description")))
               .withColumn("commodity_tuple", classify_spark(col("product_description_cleaned")))
               .withColumn("score", col("commodity_tuple").getItem("score"))
               .withColumn("commodity", col("commodity_tuple").getItem("commodity")))

# COMMAND ----------

df_towrite = (df_clean
                   .select("product_description",
                          "warehouse_customer_name",
                          "product_description_cleaned",
                          "commodity",
                          "score"))
df_towrite.display()

# COMMAND ----------

# MAGIC %md ## Create prod-bronze table

# COMMAND ----------

overwrite = True
if overwrite : 
    tbl_name = "prod_bronze.lineage_commodities_poc"
    (df_towrite
     .write
     .format('delta')
     .mode('overwrite')
     .option("overwriteSchema", "true")
     .option('header','true')
     .saveAsTable(tbl_name)
    )
    print(f"saved {tbl_name}")

# COMMAND ----------

# MAGIC %md Time Comments: Took about 20 min to create

# COMMAND ----------

assert spark.sql("select count(*) as num from prod_bronze.lineage_commodities_poc").select("num").collect()[0][0] == df_towrite.count()

# COMMAND ----------


