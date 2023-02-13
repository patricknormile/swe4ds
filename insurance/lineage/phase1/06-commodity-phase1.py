# Databricks notebook source
# MAGIC %md # Setup
# MAGIC - Create the output table if it does not exist.
# MAGIC - Get the max timestamp of upstream data for incremental load.
# MAGIC - Set run mode based on "Run Mode" widget.

# COMMAND ----------

# MAGIC %run "./lineage-config"

# COMMAND ----------

output_tbl = "parsyl.prod_bronze.lineage_commodities"
spark.conf.set('parsyl.output_tbl', output_tbl) # Allow access from SQL cells

# COMMAND ----------

# MAGIC %sql
# MAGIC create table if not exists ${parsyl.output_tbl} (
# MAGIC   lineage_commodities_key bigint,
# MAGIC   description string,
# MAGIC   item_category_description string,
# MAGIC   product_description__c string,
# MAGIC   commodity string,
# MAGIC   score float,
# MAGIC   source_updated_at timestamp,
# MAGIC   created_at timestamp
# MAGIC );

# COMMAND ----------

max_ts = spark.sql(f"select coalesce(max(source_updated_at)::string, 0::timestamp::string) from {output_tbl}").head()[0]
spark.conf.set('parsyl.max_ts', max_ts)

# COMMAND ----------

dbutils.widgets.dropdown('Run Mode', 'Incremental', ['Incremental', 'Full Refresh', 'Debug'])
run_mode = load_utils.parse_run_mode(dbutils.widgets.get('Run Mode'))

debug = run_mode == RunMode.DEBUG
# Note that we are using > because it is highly unlikely that there will be records in the new batch that have an
# identical timestamp to ones in the previous batch.
source_condition = f'ADS_LAST_UPDATED_DATETIME_UTC > \'{max_ts}\'' if run_mode == RunMode.INCREMENTAL else 'true'
spark.conf.set('parsyl.source_condition', source_condition)

# COMMAND ----------

# MAGIC %md # Use vector similarities for phase 1
# MAGIC Steps to generate commodity category: <br>
# MAGIC - Clean abbreviations by selecting the word from a corpus of product descriptions that has the shortest string edit distance to the abbreviation.
# MAGIC - Calculate vector similarity between cleaned product description and each commodity category. Select category with the highest similarity score.
# MAGIC - Produce prod-bronze table with one commodity category per unique combo of description and item_category_description (equivalent to customer name in more cases). Includes vector similarity score for commodity category.
# MAGIC - Based on notebook phase1/04-commodity-nlp-dataset, label accuracy section plot, I recommend to cut off the similarities at 0.60 for best trade-off between completeness and accuracy. But all description - item_category_description pairs are included in the prod-bronze table so that this can be tuned more adaptively.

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
    'durable paper plastic box cardbard plate cutlery pallet'
]

#This is still a lot of categories.... we'll see.

# COMMAND ----------

# MAGIC %sh
# MAGIC # The version of the model that is downloaded needs to match the version of spacy installed on the cluster.
# MAGIC # For runtime 12.1 ML, the spacy version is 3.4.3.
# MAGIC # The en_core_web_lg-3.4.x releases are compatible with this spacy version, so we select the most recent patch release of this version.
# MAGIC pip install "https://github.com/explosion/spacy-models/releases/download/en_core_web_lg-3.4.1/en_core_web_lg-3.4.1.tar.gz"

# COMMAND ----------

import spacy
import nltk
from nltk.metrics.distance import edit_distance

nltk.download('punkt', download_dir='/dbfs/databricks/nltk_data')
nlp = spacy.load('en_core_web_lg')

# COMMAND ----------

# MAGIC %sql
# MAGIC select
# MAGIC   description,
# MAGIC   item_category_description,
# MAGIC   max(ADS_LAST_UPDATED_DATETIME_UTC) as source_updated_at
# MAGIC from
# MAGIC   parsyl.prod_bronze.lineage_item
# MAGIC where
# MAGIC   ${parsyl.source_condition}
# MAGIC   -- Ensure that at least one of description or item_category_description has at least one non-whitespace character.
# MAGIC   and (
# MAGIC     trim(coalesce(description, '')) <> ''
# MAGIC     or
# MAGIC     trim(coalesce(item_category_description, '')) <> ''
# MAGIC   )
# MAGIC group by
# MAGIC   description,
# MAGIC   item_category_description

# COMMAND ----------

df = _sqldf

# COMMAND ----------

# TODO: Create bronze table from this data set.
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
      select
        explode(split(lower(long_name) || " " || lower(ingredients_english), '\\\W+')) as term
      from
        lineage_products
    ), term_freq as (
      select
        term,
        count(*) as freq
      from
        corpus
      group by
        term
    )
    select
      *
    from term_freq
    where
      length(term) > 1
      and freq > 1
    order by
      freq desc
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
    'brskt': 'brisket',
    'tndln': 'tenderloin',
    'bnls': 'boneless',
    'ckn': 'chicken',
    'chkn': 'chicken',
    'chckn': 'chicken',
    'chick': 'chicken',
    'chck': 'chicken',
    'tndr': 'tender',
    'skn': 'skin',
    'sknls': 'skinless',
    'nug': 'nugget',
    'bst': 'breast',
    'brst': 'breast',
    'turk': 'turkey',
    'trky': 'turkey',
    'fz': 'frozen',
    'frzn': 'frozen',
    'freezr': 'freezer',
    'refrig': 'refrigerated',
    'lb': 'pound',
    'oz': 'ounce',
    'gal': 'gallon',
    'slmn':'salmon',
    'shrmp': 'shrimp',
    'fsh': 'fish',
    'smkd': 'smoked',
    'smked': 'smoked',
    'choc': 'chocolate',
    'icrm': 'icecream',
    'ygt': 'yogurt',
    'crm': 'cream',
    'chees': 'cheese',
    'chs': 'cheese',
    'chse': 'cheese',
    'veg': 'vegetable',
    'broc': 'broccoli',
    'pepp': 'pepper',
    'ging': 'ginger',
    'spnch': 'spinach',
    'cauli': 'cauliflower',
    'pmpk': 'pumpkin',
    'appl': 'apple',
    'chry': 'cherry',
    'hny': 'honey',
    'pza':'pizza',
    'pizz':'pizza',
    'lsgna': 'lasagna',
    'orig':'original',
    'org': 'organic',
    'reg': 'regular',
    'shrd': 'shredded',
    'unckd': 'uncooked'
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
    return [
        sorted_cats[0][0].text,
        scores[0],
        sorted_cats[1][0].text,
        scores[1],
        sorted_cats[2][0].text,
        scores[2]
    ]


schema = StructType([
    StructField("commodity", StringType()),
    StructField("score", FloatType()),
    StructField("commodity1", StringType()),
    StructField("score1", FloatType()),
    StructField("commodity2", StringType()),
    StructField("score2", FloatType())
])
classify_spark = udf(lambda s: classify(s), schema)

# COMMAND ----------

# MAGIC %md ## Assign best commodity

# COMMAND ----------

(df
    .fillna("")
    .select("description",
            "item_category_description",
            "source_updated_at",
            f.concat_ws(" ",col("description"),col("item_category_description")).alias("long_description"))
    .withColumn("product_description__c", clean_desc_spark(col("long_description")))
    .withColumn("commodity_tuple", classify_spark(col("product_description__c")))
    .withColumn("score", col("commodity_tuple").getItem("score"))
    .withColumn("commodity", col("commodity_tuple").getItem("commodity"))
    .createOrReplaceTempView('lineage_commodities_clean')
)
"""
               .withColumn("score_1", col("commodity_tuple").getItem("score1"))
               .withColumn("commodity_1", col("commodity_tuple").getItem("commodity1"))
               .withColumn("score_2", col("commodity_tuple").getItem("score2"))
               .withColumn("commodity_2", col("commodity_tuple").getItem("commodity2")))"""

# COMMAND ----------

# MAGIC %md Per Patrick's suggestion: I tried looking at the 2nd and 3rd best commodity categorization. A lot of times looking at the top 2 or 3 commodity types with scores >.65 does help better describe the product. However, I'm not sure how to usefully share this info with the UWs. So far, we've been sharing bar graphs of the distribution of commodities. If we used multiple categories to describe an item, the bar graphs would double count items and give a misleading view into the volume of goods. I'm going to table this idea for now but it definitely does shed more light on products that are mixed category.

# COMMAND ----------

# MAGIC %sql
# MAGIC select
# MAGIC   xxhash64(item_category_description, description) as lineage_commodities_key
# MAGIC   ,description
# MAGIC   ,item_category_description
# MAGIC   ,product_description__c
# MAGIC   ,commodity
# MAGIC   ,score
# MAGIC   ,source_updated_at
# MAGIC   ,current_timestamp() as created_at
# MAGIC from
# MAGIC   lineage_commodities_clean
# MAGIC 
# MAGIC union all
# MAGIC 
# MAGIC select
# MAGIC   0 as lineage_commodities_key
# MAGIC   ,'Unknown' as description
# MAGIC   ,'Unknown' as item_category_description
# MAGIC   ,'' as product_description__c
# MAGIC   ,'unknown' as commodity
# MAGIC   ,0 as score
# MAGIC   ,0::timestamp as source_updated_at
# MAGIC   ,0::timestamp as created_at

# COMMAND ----------

df_towrite = _sqldf

# COMMAND ----------

if debug:
    df_towrite.display()
else:
    # Force parallel materialization.
    df_towrite.cache().count()

# COMMAND ----------

# MAGIC %md ## Create prod-bronze table

# COMMAND ----------

load_utils.perform_load(df_towrite, output_tbl, "lineage_commodities_key", run_mode)

# COMMAND ----------

# MAGIC %md Time Comments: Took about 1.5 hrs to create
