# Databricks notebook source
# MAGIC %run "./lineage-config"

# COMMAND ----------

# MAGIC %md # Goal of this notebook is to compare warehouse customers in the seafood & produce industries
# MAGIC 
# MAGIC - Systematically find seafood & produce customers
# MAGIC - Use computed metrics to compare
# MAGIC - Ensure sensibility of comparisons
# MAGIC - Compare to other industries
# MAGIC 
# MAGIC Run this on single-node-large

# COMMAND ----------

# MAGIC %md ## Load in relevant data & models

# COMMAND ----------

#%sh
#pip install "https://github.com/explosion/spacy-models/releases/download/en_core_web_lg-3.2.0/en_core_web_lg-3.2.0.tar.gz"

# COMMAND ----------

#nlp = spacy.load('en_core_web_lg')

with open(os.path.join(lineage_project_dir, 'customer_comparison_stats.pkl'), 'rb') as file : 
    customer_stats = pickle.load(file)

cleaned_inventory = (
    spark
    .read
    .format('delta')
    .option('header','true')
    .load(os.path.join(lineage_project_dir_spark, 'cleaned_inventory'))
)

customer_facility_metrics = (
    spark
    .read
    .format('delta')
    .option('header','true')
    .load(os.path.join(lineage_project_dir_spark, 'customer_by_facility_metrics'))
)

with open(os.path.join(lineage_project_dir, 'wikipedia_customer_desc.pkl'), 'rb') as file : 
    wiki_summary = pickle.load(file)

# COMMAND ----------

# plotting functions 
retr = lambda x ,field ,facility : (cleaned_inventory
                                    .filter((col('facility_id')==facility) & (col('warehouse_customer_name')==x))
                                    .select(field)
                                    .toPandas()
                                    .values
                                    .ravel()
                                   )
def get_subset_dists(compare_custs: list, facility:int, field='dwell_time') : 
    """
    get the distribution of field by customers & compare to overall for facility
    """
    dist_all = cleaned_inventory.filter(col('facility_id')==facility).select(field).toPandas().values.ravel()
    out = [retr(c,field, facility) for c in compare_custs]
    out.append(dist_all)
    return out
    
def compare_dists(compare_custs : list, facility : int, field='dwell_time') : 
    """
    make a density plot of the different distributions
    """
    dists = get_subset_dists(compare_custs, facility, field)
    fig, ax = plt.subplots()
    sns.kdeplot(dists[-1], ax=ax, fill=True)
    for i in dists[:-1] :
        sns.kdeplot(i, ax=ax)
    leg = compare_custs + [f'All for facility {facility}']
    if ax.get_xlim()[1] > 1500 : 
        ax.set_xlim((-10, 150))
    ax.set_xlabel(field)
    plt.legend(leg)
    plt.show()

# COMMAND ----------

compare_dists(['Lamb Weston','Deep Foods INC','JM Smucker Company','Wild Fork Foods'],47,'dwell_time')
compare_dists(['Lamb Weston','Deep Foods INC','JM Smucker Company','Wild Fork Foods'],47,'temp_column')

# COMMAND ----------

compares = ['Lamb Weston','Deep Foods INC','JM Smucker Company','Wild Fork Foods']
for c in compares : 
    try : 
        print(wiki_summary[c])
    except : 
        print(f"{c} not found")

# COMMAND ----------

hlfi = 'High Liner Foods Incorporated'
psg = 'Pacific Seafood Group'
print(wiki_summary[hlfi])
print(wiki_summary[psg])

# COMMAND ----------

# MAGIC %md #Find a set of customers that send seafood and some that don't
# MAGIC 
# MAGIC not perfect but we'll roll with this for now & see how it does

# COMMAND ----------

words = """Fresh Fish
Frozen Fish
Frozen Shellfish
Unpasteurized Refrigerated ROP Seafood
Pasteurized Refrigerated ROP Seafood
Frozen ROP Seafood shrimp halibut tilapia oysters 
Live Shellfish
Shucked Fresh Shellfish""".lower()
tokens = list(set(nltk.word_tokenize(words)))
#wiki_summary
seafood = []
not_seafood = []
for k,v in wiki_summary.items() : 
    newtok = list(set(nltk.word_tokenize(v.lower())))
    if np.array([True if tok in newtok else False for tok in tokens]).any() : 
        foundwords = set(newtok).intersection(set(tokens))
        foundwords = [tok for tok in tokens if tok in newtok]
        print(k, foundwords)
        if 'seafood' in foundwords : 
            seafood.append(k)
        else : 
            not_seafood.append(k)

# COMMAND ----------

seafood, not_seafood

# COMMAND ----------

seafood_fac = [60,44]
df = (customer_facility_metrics
      .sort(col('row_count_custfac').desc())
      .select('facility_id','warehouse_customer_name')
      .dropDuplicates(['warehouse_customer_name'])
      .toPandas()
     )
df = df[df['warehouse_customer_name'].isin(not_seafood)]
not_seafood_fac_map = dict(zip(df['warehouse_customer_name'].values, df['facility_id'].values))
not_seafood_fac = [int(not_seafood_fac_map[x]) for x in not_seafood]

# COMMAND ----------

[*map(len,[not_seafood_fac,not_seafood])]

# COMMAND ----------

prod_descs = lambda wc, fac : np.unique(retr(wc, 'product_description', fac))
seafood_prod_descs = np.concatenate([prod_descs(x,y) for x,y in zip(seafood, seafood_fac)])
not_seafood_prod_descs = np.concatenate([prod_descs(x,y) for x,y in zip(not_seafood, not_seafood_fac)])
[*map(len,[seafood_prod_descs,not_seafood_prod_descs])]

# COMMAND ----------

ones, zeros = np.ones_like(seafood_prod_descs), np.zeros_like(not_seafood_prod_descs)
df_ones = pd.DataFrame(zip(seafood_prod_descs,ones),columns=['description','target'])
df_zeros = pd.DataFrame(zip(not_seafood_prod_descs,zeros),columns=['description','target'])
df_seafood_sample = pd.concat([df_ones,df_zeros], axis=0)
df_seafood_sample

# COMMAND ----------

# MAGIC %md ### Roughly predict if a customer is seafood related
# MAGIC 
# MAGIC I don't expect this to work great because of the naive bayes classifier, I have no idea if I have the right class balance (4%/96% roughly) but it may just work well enough. plus it will be fast AF
# MAGIC 
# MAGIC This worked better than I thought, but most of the seafood is in Seattle or west coast, so could just be biased on those facilities. however it presents me with a lot of seafood options quickly
# MAGIC 
# MAGIC Need to check if there are any non-frozen seafood customers, because all these appear to be frozen

# COMMAND ----------

from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.naive_bayes import MultinomialNB, BernoulliNB #using these for speed, but probably won't work great
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from sklearn.pipeline import Pipeline
import mlflow

model_path = os.path.join(lineage_project_dir,'naive_bayes_model_with_countvec')
model_again = False 

if model_again : 
    X,y = df_seafood_sample['description'],df_seafood_sample['target']
    X_train, X_test, y_train, y_test = train_test_split(X,y, random_state=38902,stratify=y, test_size=0.5)

    pipe = Pipeline(
        [
            ('countvec',CountVectorizer(analyzer='char_wb', ngram_range=(3,5))),
            ('nb', MultinomialNB())
        ]
    )

    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    #y_pred = nb.predict(X_test_vec)
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test,y_pred)
    mlflow.log_metric('accuracy',acc)
    mlflow.log_metric('precision',prec)
    mlflow.log_metric('recall',rec)
    mlflow.log_metric('f1 score',f1)
    print(acc, prec, rec, f1)
    print(confusion_matrix(y_test,y_pred)) #it actually works alright! especially the high-ish recall is desired. way better than I expected
    mlflow.sklearn.save_model(pipe, model_path)
else : 
    pipe = mlflow.pyfunc.load_model(model_path)

# COMMAND ----------

# MAGIC %md ## Now try this on all descriptions to see if some warehouse customers are likely seafood

# COMMAND ----------

df = (customer_facility_metrics
      .sort(col('row_count_custfac').desc())
      .select('facility_id','warehouse_customer_name')
      #.dropDuplicates(['warehouse_customer_name'])
      .toPandas()
     )
df

# COMMAND ----------

def get_descriptions(wc) : 
    """
    retrieve all descriptions for warehouse customer name
    at all locations & store in a df
    """
    minidf = df[df['warehouse_customer_name']==wc].copy()
    facs = minidf['facility_id'].values
    newdf = pd.DataFrame()
    for i in facs : 
        descs = prod_descs(wc, int(i))
        wc_array = np.full_like(descs, fill_value=wc, dtype=f"U{len(wc)}")
        fac_array = np.full_like(descs, fill_value=i, dtype=int)
        adddf = pd.DataFrame(zip(wc_array,fac_array,descs),
                             columns=['warehouse_customer','facility_id','description'])
        newdf = pd.concat([newdf, adddf])
    return newdf

def get_all_df() : 
    """
    get all descriptions for all
    """
    wc_names = np.unique(df['warehouse_customer_name'].values)
    dfout = pd.DataFrame()
    for wc in wc_names : 
        df_add = get_descriptions(wc)
        dfout = pd.concat([dfout, df_add])
    return dfout

redo = False
pth = os.path.join(lineage_project_dir,'all_wc_descriptions')
if redo : 
    #takes about 6 minutes on single-node-large
    all_descs = get_all_df()
    all_descs.to_parquet(pth)
else : 
    all_descs = pd.read_parquet(pth)

# COMMAND ----------

prediction = pipe.predict(all_descs['description'])
all_descs['seafood_estimated'] = prediction
customer_piv = all_descs.pivot_table(
    index='warehouse_customer',
    columns='seafood_estimated',
    values='description',
    aggfunc=len,
    fill_value=0
)
#customer_piv['seafood_percentage_estimated'] = customer_piv
customer_piv = customer_piv.reset_index()
customer_piv.columns = ['warehouse_customer','predicted_not_seafood','predicted_seafood']
customer_piv['pct_predicted_seafood'] = customer_piv['predicted_seafood'] / (customer_piv['predicted_not_seafood']+ customer_piv['predicted_seafood'])
customer_piv.sort_values('pct_predicted_seafood',ascending=False).head(50)

# COMMAND ----------

customer_piv.sort_values('pct_predicted_seafood',ascending=False).head(50)['warehouse_customer'].values

# COMMAND ----------

seafood_companies = ['Slade Gorton & Co.','Pacific Seafood Group', 'Westward Seafoods, Inc.',
       'Alyeska Seafoods, Inc.','Sleeping Giant Inc.','Coastal Villages Seafoods LLC','High Liner Foods Incorporated',
        'Chang International (Qingdao)','F. W. Bryce, Inc.','Seatech Corporation','Panapesca USA Corp.',
         'Northern Seafood Sales','Uwajimaya, RCS Seafood','Wild For Salmon','Chesapeake Bay Packing, LLC',
          'Pacific Sustainable Seafood','Orca Bay Foods, LLC','E&E Foods Corporation','Pike Place Fish Market Inc',
           'Da Yang Seafood','Leader Creek Fisheries, L.L.C.','Trident Seafoods Corporation',
            'Southwind Foods / Great American Seafood Imports','South Bend Products','Great Western Pacific, Inc.',
             'Silver Bay Seafoods, L.L.C.']
some_seafood = ['Limson Trading, Inc.','KJC America']
fresh_produce_companies = ['Boardman Foods, Inc.','Del Monte Foods, Inc.','Green Garden Produce, LLC'] # FROZEN TOO
nuts = ['La Nogalera USA Inc.','New Aces, Inc.']

# COMMAND ----------

customer_piv[(customer_piv['pct_predicted_seafood']<=0.25)&(~customer_piv['warehouse_customer'].isin(seafood_companies))&
             (customer_piv['warehouse_customer'].str.contains('Seafood'))]

# COMMAND ----------

seafood_companies.extend(['American Seafoods Group LLC','Arctic Seafoods','Bornstein Astoria Pacific Seafoods, Inc.','Bumble Bee Seafoods, L.P.',
                         'Ocean Seafoods Co.'])
seafood_companies

# COMMAND ----------

# MAGIC %md ### Now you have your seafood cohort! 🥳

# COMMAND ----------

facility_lookup = customer_facility_metrics.select('facility_id','facility_name','name','state').distinct().toPandas()
facility_lookup = facility_lookup.set_index('facility_id')

# COMMAND ----------

df_seafood = df[df['warehouse_customer_name'].isin(seafood_companies)]

fac_with_seafood = np.unique(df_seafood['facility_id'].values)
def plot_seafood_at_fac(facility) : 
    """
    plot the known seafood companies for a given facility
    compare dwell times & temp column
    """
    cust_list = [*df_seafood[df_seafood['facility_id']==facility]['warehouse_customer_name'].values]
    compare_dists(cust_list, facility, 'dwell_time')
    compare_dists(cust_list, facility, 'temp_column')


# COMMAND ----------

def plot_location_info(facility) : 
    """
    put a big box with name & state before plot
    """
    data = facility_lookup.loc[facility]
    name = data['name']
    state = data['state']
    plt.figure(figsize=(12,0.5))
    plt.text(x=0,y=0.5,s=f"{name}, {state}",fontsize=30)
    plt.grid(False)
    plt.xticks([])
    plt.yticks([])
    plt.show()
    
for fac in fac_with_seafood : 
    plot_location_info(fac)
    plot_seafood_at_fac(int(fac))

# COMMAND ----------

# MAGIC %md
# MAGIC 
# MAGIC #### Temperature data validation ideas - 
# MAGIC PFSCM - product profiles ; -30,-20 C??
# MAGIC 
# MAGIC carrier - how cold do goods get? most are arriving on a truck, how cold do the A&M trucks get

# COMMAND ----------

sf_seattle = customer_facility_metrics.filter((col('facility_id')==94) & (col('warehouse_customer_name').isin(seafood_companies))).toPandas()
sf_seattle

# COMMAND ----------

def compare_dists_big(compare_custs : list, facility : int, field='dwell_time') : 
    """
    make a density plot of the different distributions
    gr8 code - literally just making figsize huge
    """
    dists = get_subset_dists(compare_custs, facility, field)
    fig, ax = plt.subplots(figsize=(20,10))
    sns.kdeplot(dists[-1], ax=ax, fill=True)
    for i in dists[:-1] :
        sns.kdeplot(i, ax=ax)
    leg = compare_custs + [f'All for facility {facility}']
    if ax.get_xlim()[1] > 1500 : 
        ax.set_xlim((-10, 150))
    ax.set_xlabel(field)
    plt.legend(leg)
    plt.show()
    
def plot_seafood_at_fac_big(facility) : 
    """
    plot the known seafood companies for a given facility
    compare dwell times & temp column
    """
    cust_list = [*df_seafood[df_seafood['facility_id']==facility]['warehouse_customer_name'].values]
    compare_dists_big(cust_list, facility, 'dwell_time')
    compare_dists_big(cust_list, facility, 'temp_column')
    
plot_location_info(94)
plot_seafood_at_fac_big(94)    

# COMMAND ----------

sf_seattle.sort_values('quantity_custfac',ascending=False).head(10)

# COMMAND ----------

# MAGIC %md ### break that down into parts to do it in plotly
# MAGIC 
# MAGIC Orca Bay is 65% of the pie
# MAGIC 
# MAGIC Of the top shippers: 
# MAGIC  
# MAGIC - orca is huge
# MAGIC - PSG & westward have good dwell times
# MAGIC - Arctic & Da Yang have worse dwell times
# MAGIC - westward seems to have some good temps
# MAGIC - psg has some warm probe temps
# MAGIC - arctic is mostly zero, if not below
# MAGIC - da yang has bad temps & dwell times
# MAGIC 
# MAGIC Not given any other info (goods, current insurance rate, quantity of stuff, etc.) it seems like westward is the best "performer" in the group

# COMMAND ----------

import plotly.figure_factory as ff

facility = 94
compare_custs = [*df_seafood[df_seafood['facility_id']==facility]['warehouse_customer_name'].values]
dwell_dists = get_subset_dists(compare_custs, facility, 'dwell_time')
temp_dists = get_subset_dists(compare_custs, facility, 'temp_column')

# COMMAND ----------

fig_dwell = ff.create_distplot(dwell_dists, compare_custs+['all'], bin_size=1)
fig_dwell.show()

# COMMAND ----------

fig_temp = ff.create_distplot(temp_dists, compare_custs+['all'], bin_size=1)
fig_temp.show()

# COMMAND ----------

# MAGIC %md # Try to do something similar on fresh produce, not frozen goods

# COMMAND ----------

produce = """
Apple, Most varieties
Apple, Cortland
Apple, McIntosh
Apple, Yellow Newtown
Apricots
Avocados, Lula and Booth No. 8
Avocados, Fuchs, Pollack, Walden
Avocados, Fuerte, Ettinger, Hass
Bananas
Beets
Blackberries
Blueberries
Cantaloupes
Carrot
Cherries, Sweet
Cherries, Sour
Corn
Cranberries
Garlic
Ginger, Roots
Grapefruit, Arizona and California
Grapefruit, Florida and Texas
Grapes, American - Catawba, Concord, etc.
Grapes, European - Thompson seedless, Red Emporor, etc.
Honeydew
Kiwifruit
Lemons
Limes
Mangoes
Melon Honeydew, Casaba, Crenshaw, Persian
Nectarines
Onion, bunch or spring
Onion, Shallots
Onion, Leeks
Oranges
Oranges, Florida and Texas
Oranges, California and Arizona
Papaya
Peaches
Pears, Bartlett William's Bon Chretien
Pears, Beurre Bosc
Pears, Comice
Pineapple, Mature-Green
Pineapple, Ripe 
Plums
Pomegranate
Table Potato, Early
Table Potato, Late
Seed Potatoes, Early
Seed Potatoes, Late
Raspberries, Black
Raspberries, Red
Winter Squash Pumpkins
Summer Squash yellow, zucchini
Strawberries
Sweet Potatoes
Tangerines
Watermelon
Yucca Cassava
fresh
Treenuts 
Peanuts
Raisins
Juice
Frozen Fruits
Hazelnuts
Walnuts
Dried Fruit
""".lower().replace(',','').replace('.','')
tokens = list(set(nltk.word_tokenize(produce)))
produce_list = []
not_produce_list = []
for k,v in wiki_summary.items() : 
    newtok = list(set(nltk.word_tokenize(v.lower())))
    if np.array([True if tok in newtok else False for tok in tokens]).any() : 
        foundwords = set(newtok).intersection(set(tokens))
        foundwords = [tok for tok in tokens if tok in newtok]
        print(k, foundwords)

# COMMAND ----------

fresh_produce_companies = ['Boardman Foods, Inc.','Del Monte Foods, Inc.','Green Garden Produce, LLC','Patagonia Foods LLC','Sunrise Growers, Inc.',
                          'Calavo Growers, Inc.'] # FROZEN TOO
juice = ['Evolution Fresh']

# COMMAND ----------

df[df['warehouse_customer_name'].isin(fresh_produce_companies+juice)]

# COMMAND ----------

# MAGIC %md ## Change of plans - just find fresh (not frozen stuff)
# MAGIC 
# MAGIC Find customers that deal with a lot of *"fresh"* goods (milk, yogurt, fruit, veggies, etc.) where fresh means things that are not frozen
# MAGIC 
# MAGIC (some of this will still be processed meals but meals that need to be consumed sooner)
# MAGIC 
# MAGIC Going to do this rahter than starting with names because there may have been some name bias with what the naive bayes classifier could see

# COMMAND ----------

get_subset_dists(['Calavo Growers, Inc.'], 161, 'product_description')[0],get_subset_dists(['Calavo Growers, Inc.'], 161, 'temp_column')[0]

# COMMAND ----------

product_avg_fresh = (cleaned_inventory
               .groupBy('product_description')
               .agg(
                   f.expr('percentile(temp_column, 0.5)').alias('median_temp'),
                   f.sum('quantity').alias('quantity_all')
               )
               .filter(col('median_temp').between(33, 40))
               .sort(col('quantity_all').desc())
              )
product_avg_fresh.display()

# COMMAND ----------

inv_fresh_customers = (cleaned_inventory
                       .join(product_avg_fresh, 'product_description', 'inner')
                       .select('warehouse_customer_name')
                       .distinct()
                      )
fresh_customer_inventory = (cleaned_inventory
                            .join(inv_fresh_customers, 'warehouse_customer_name', 'inner')
                            .filter(col('warehouse_customer_name')!='nan')
                           )
fresh_customer_inventory = (fresh_customer_inventory
                            .join(product_avg_fresh, 'product_description','left')
                            .withColumn('good_is_fresh', f.when(col('median_temp').between(33,40), lit(1)).otherwise(lit(0)))
                           )
fresh_customer_inventory.groupBy('warehouse_customer_name').agg(f.sum('quantity').alias('q')).sort(col('q').desc()).display()

# COMMAND ----------

w = Window().partitionBy('warehouse_customer_name')
fresh_customer_inventory.withColumn('pct_fresh', f.mean('good_is_fresh').over(w)).display()

# COMMAND ----------

(
    fresh_customer_inventory
    .groupBy('warehouse_customer_name')
    .agg(f.mean('good_is_fresh').alias('fresh_rate'),f.sum('quantity').alias('q'))
    .filter(col('fresh_rate') > 0.5)
    .sort(col('q').desc())
    .display()
)

# COMMAND ----------

fresh_companies = (
    fresh_customer_inventory
    .groupBy('warehouse_customer_name')
    .agg(f.mean('good_is_fresh').alias('fresh_rate'),f.sum('quantity').alias('q'))
    .filter((col('fresh_rate') > 0.5) & (col('q') > 10000))
    .sort(col('q').desc())
    .toPandas()
)
df_fresh = df[df['warehouse_customer_name'].isin(fresh_companies['warehouse_customer_name'])]
def plot_fresh_at_fac(facility) : 
    """
    plot the known seafood companies for a given facility
    compare dwell times & temp column
    """
    cust_list = [*df_fresh[df_fresh['facility_id']==facility]['warehouse_customer_name'].values]
    compare_dists(cust_list, facility, 'dwell_time')
    compare_dists(cust_list, facility, 'temp_column')
    
fac_list = np.unique(df_fresh['facility_id'].values)
for fac in fac_list : 
    plot_location_info(fac) 
    plot_fresh_at_fac(int(fac))

# COMMAND ----------

def get_dwell_temp_fresh(facility) :
    """
    dwell & temp distribution to be used in plotly
    """
    compare_custs = [*df_fresh[df_fresh['facility_id']==facility]['warehouse_customer_name'].values]
    dwell_dists = get_subset_dists(compare_custs, facility, 'dwell_time')
    temp_dists = get_subset_dists(compare_custs, facility, 'temp_column')
    return dwell_dists, temp_dists, compare_custs
facs_to_look_at = [12,13,25,30,41,46,47,161,182,476]

# COMMAND ----------

d,t,c = get_dwell_temp_fresh(182)

# COMMAND ----------

fig = ff.create_distplot(t, c+['all'], bin_size=1)
#Trentin USA has really stable temps, others have some outliers
fig.show()

# COMMAND ----------

# MAGIC %md ## Segment product descriptions
# MAGIC 
# MAGIC product description, company, company fresh percent, if product is fresh
# MAGIC 
# MAGIC Guess is there will be dairy, fresh, processed but needs to be refrigerate, processed and needs to be frozen, doesn't really need to be refrigerated (dog food, spices, flour, etc.)

# COMMAND ----------

sel_fields = ['product_description','warehouse_customer_name','good_is_fresh','pct_fresh',]

cust_quantity_lb = 10000
w = Window().partitionBy('warehouse_customer_name')
descriptions_data = (fresh_customer_inventory
                     .withColumn('pct_fresh', f.mean('good_is_fresh').over(w))
                     .withColumn('quantity_cust', f.sum('quantity').over(w))
                     .filter((col('pct_fresh') > 0.5) & (col('quantity_cust') > cust_quantity_lb))
                     .select(sel_fields)
                     .dropDuplicates(['product_description','warehouse_customer_name'])
                     .toPandas()
                    )
descriptions_data

# COMMAND ----------

descriptions_data['warehouse_customer_name'].value_counts()

# COMMAND ----------

descriptions_data['good_is_fresh'].value_counts()

# COMMAND ----------

# MAGIC %md ### Company name features

# COMMAND ----------

farm_words = ['farms','farm',]
dairy_words = ['milk','cream','creamery','dairy',]
fruit_words = ['fruit','vegetable','citrus','onion','growers','cranberries','berries','produce']
processed_words = ['packing','foods','finished']
def company_name_has_strings(series, words:list) : 
    """
    check if a company name has these strings
    this is a guess on if they will matter, names
    are just marketing afterall 
    """
    series = series.str.lower()
    ones = np.ones_like(np.array(words), dtype=np.int64)
    conds = [series.str.contains(x) for x in words]
    return np.select(conds, ones, 0)
series = descriptions_data['warehouse_customer_name']
descriptions_data['company_farm_words'] = company_name_has_strings(series, farm_words)
descriptions_data['company_dairy_words'] = company_name_has_strings(series, dairy_words)
descriptions_data['company_produce_words'] = company_name_has_strings(series, fruit_words)
descriptions_data['company_processed_words'] = company_name_has_strings(series, processed_words)

# COMMAND ----------

vc = lambda x : descriptions_data[x].value_counts()
company_fields = ['company_farm_words','company_dairy_words','company_produce_words','company_processed_words']
[*map(vc, company_fields)]

# COMMAND ----------

# MAGIC %md ### Goods features

# COMMAND ----------

tvec = TfidfVectorizer(analyzer='char_wb', ngram_range=(3,5), strip_accents='ascii')
X = tvec.fit_transform(descriptions_data['product_description'])
X.shape

# COMMAND ----------

X_df = pd.concat(
    [        
        descriptions_data[company_fields],
        pd.DataFrame(X.toarray(), columns=tvec.get_feature_names_out()),
        descriptions_data[['good_is_fresh','pct_fresh']]
    ],
    axis=1,
    ignore_index=True
)
X_df.columns = company_fields + [*tvec.get_feature_names_out()] + ['good_is_fresh','pct_fresh']
X_df.shape # terrible dimensionality 

# COMMAND ----------

# MAGIC %md ### Just going to throw this at a clustering alg and see if anything happens

# COMMAND ----------

from sklearn.manifold import TSNE, MDS, Isomap
X_tsne = TSNE(n_components=2, metric='cosine').fit_transform(X_df)


# COMMAND ----------

# maybe some justification for clusters?
plt.scatter(X_tsne[:,0], X_tsne[:,1],)
plt.show()

# COMMAND ----------

from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
pca = PCA(n_components = 8,random_state=8938)
X_pca = pca.fit_transform(X_df)

# COMMAND ----------

ks = [*range(3,13)]
scores = [KMeans(k, random_state=546421).fit(X_pca).score(X_pca) for k in ks] 
plt.plot(ks, scores)

# COMMAND ----------

km = KMeans(5, random_state=546421) 
km.fit(X_pca)
X_df['label'] = km.labels_

# COMMAND ----------

def get_top_features_cluster(tf_idf_array, prediction, n_feats):
    labels = np.unique(prediction)
    dfs = []
    for label in labels:
        id_temp = np.where(prediction==label) # indices for each cluster
        x_means = np.mean(tf_idf_array[id_temp], axis = 0) # returns average score across cluster
        sorted_means = np.argsort(x_means)[::-1][:n_feats] # indices with top 20 scores
        features = tvec.get_feature_names()
        best_features = [(features[i], x_means[i]) for i in sorted_means]
        df = pd.DataFrame(best_features, columns = ['features', 'score'])
        dfs.append(df)
    return dfs
dfs = get_top_features_cluster(X.toarray(), X_df['label'], 30)

# COMMAND ----------

for i in range(5) : 
    plt.figure(figsize=(8,6))
    sns.barplot(x = 'score' , y = 'features', orient = 'h' , data = dfs[i][:30])
    size = (X_df['label']==i).sum()
    plt.title(f"tfidf importance, cluster {i}, size {size}")
    plt.show()

# COMMAND ----------

# MAGIC %md #### by the looks of it,
# MAGIC 
# MAGIC Cluster 0 is yogurt? & Cheese? lots of stuff, has kombucha
# MAGIC 
# MAGIC Cluster 1 is maybe meat? 
# MAGIC 
# MAGIC Cluster 2 is liquids? plant based stuff?
# MAGIC 
# MAGIC Cluster 3 is often dairy?
# MAGIC 
# MAGIC Cluster 4 is packaged meals? (pizza, personal meals , super proccessed)
# MAGIC 
# MAGIC not perfect but at least you can isolate dairy
# MAGIC 
# MAGIC seems like company name may have had more of an influence than I had hoped :(

# COMMAND ----------

X_df.groupby(['label'])[company_fields].agg('mean')

# COMMAND ----------

top_company = lambda x : series[(X_df['label']==x)].value_counts().iloc[:10]
[*map(top_company, range(5))]

# COMMAND ----------

descriptions_data['label'] = X_df['label']
descriptions_data

# COMMAND ----------

company_piv = descriptions_data.pivot_table(index='warehouse_customer_name',columns='label',aggfunc=len,values='good_is_fresh',fill_value=0)
company_piv['winning_cluster'] = company_piv.apply(np.argmax, axis=1)
company_piv['winning_cluster'].value_counts()

# COMMAND ----------

descriptions_data[descriptions_data['warehouse_customer_name']=='Lactalis American Group, Inc.'].sample(20)

# COMMAND ----------

# MAGIC %md #Dairy
# MAGIC 
# MAGIC not much you can compare, Iceland milk looks pretty stable, aurora organic dairy (?) might be good. heritage farms has low incoming variability in temp & moves goods through quickly, though is smaller

# COMMAND ----------

dairy_companies = [*company_piv[company_piv['winning_cluster']==3].index]
df_dairy = df[df['warehouse_customer_name'].isin(dairy_companies)]
def plot_dairy_at_fac(facility) : 
    """
    plot the known seafood companies for a given facility
    compare dwell times & temp column
    """
    cust_list = [*df_dairy[df_dairy['facility_id']==facility]['warehouse_customer_name'].values]
    compare_dists(cust_list, facility, 'dwell_time')
    compare_dists(cust_list, facility, 'temp_column')
    
fac_list = np.unique(df_dairy['facility_id'].values)
for fac in fac_list : 
    plot_location_info(fac) 
    plot_dairy_at_fac(int(fac))

# COMMAND ----------

cols_want = ['facility_id',
 'warehouse_customer_name',
 'facility_name',
 'temp_mean_custfac',
 'temp_std_custfac',
 'temp_mean_fac',
 'temp_std_fac',
 'median_dwell_custfac',
 'pctl80_dwell_custfac',
 'pctl90_dwell_custfac',
 'median_dwell_fac',
 'pctl80_dwell_fac',
 'pctl90_dwell_fac',
 'state',
 'quantity_custfac',
 'quantity_fac',
 'unq_customers',
 'median_rank',
 'pctl80_rank',
 'pctl90_rank',
 'dwell_better_med',
 'dwell_better_80',
 'dwell_better_90',
 'incoming_temp_volatility_better',
 'incoming_temp_mean_lower']
dairy_spark = spark.createDataFrame(df_dairy)
(customer_facility_metrics
 .join(dairy_spark, ['facility_id','warehouse_customer_name'],'inner')
 .select(cols_want)
).display()

# COMMAND ----------

# MAGIC %md Find ideal temperature bands for Milk from Marissa & see how well these do

# COMMAND ----------

# MAGIC %md # Other, Non-dairy

# COMMAND ----------

c_companies = [*company_piv[company_piv['winning_cluster']==0].index]
df_c = df[df['warehouse_customer_name'].isin(c_companies)]
def plot_dairy_at_fac(facility) : 
    """
    plot the known seafood companies for a given facility
    compare dwell times & temp column
    """
    cust_list = [*df_dairy[df_dairy['facility_id']==facility]['warehouse_customer_name'].values]
    compare_dists(cust_list, facility, 'dwell_time')
    compare_dists(cust_list, facility, 'temp_column')
    
#fac_list = np.unique(df_dairy['facility_id'].values)
#for fac in fac_list : 
#    plot_location_info(fac) 
#    plot_dairy_at_fac(int(fac))
descriptions_data[descriptions_data['warehouse_customer_name'].isin(c_companies)].sample(50)


# COMMAND ----------

# MAGIC %md #Non-Dairy

# COMMAND ----------

non_dairy_milks = ['oat','almond','almn','soy','pea ','cashe','pistac']
non_dairy_companies = ['Whitewave Foods Co','Danone North America, LLC','SmithFoods Inc','Coca Cola Company','Flavormine, Inc.'] #not all their stuff
def series_has(series, words) : 
    """
    find all in series with words
    """
    series = series.str.lower()
    ones = np.ones_like(np.array(words), dtype=np.int64)
    conds = [series.str.contains(x) for x in words]
    return np.select(conds, ones, 0)
nd_desc = [*descriptions_data[series_has(descriptions_data['product_description'],non_dairy_milks)==1].product_description]
(
    cleaned_inventory
    .withColumn('non_dairy',
                f.when(col('product_description').isin(nd_desc),
                      lit(1)
                      )
               .otherwise(lit(0))
               )
    .groupBy('non_dairy')
    .agg(f.sum('quantity').alias('quantity'))
).show()

# COMMAND ----------

# MAGIC %md # Summary - 
# MAGIC 
# MAGIC seafood seems to be all super frozen, no real risk there. mostly through seattle but may have some bias in the NB classifier I made
# MAGIC 
# MAGIC Limited to fresh goods based on median temperature, there seem to be some categories like dairy, processed meals, cheeses, etc.
# MAGIC 
# MAGIC There are some stable dairy producers coming through denver & IL
# MAGIC 
# MAGIC Non-dairy might be a good category
# MAGIC 
# MAGIC do something different on clustering, like take out company name & numbers? 
# MAGIC 
# MAGIC cheeses might be more volatile & interesting
# MAGIC 
# MAGIC as well as beverages (kombucha)
# MAGIC 
# MAGIC if you can get fruit from companies like albertsons, etc.

# COMMAND ----------

# MAGIC %md # Fresh Produce/processed produce
# MAGIC 
# MAGIC Some warehouse customers have raw produce (farms, onions, carrots)
# MAGIC 
# MAGIC Some have processed fruit (grocery stores, sliced apples, sliced carrots, etc.)

# COMMAND ----------

produce_fresh = ['Pier-C Produce Inc','Boardman Foods, Inc.']
#Albertson's Companies, Inc tends to have veggies go through too

# COMMAND ----------

# MAGIC %md # Cargill
# MAGIC 
# MAGIC Already a customer, not always frozen meat

# COMMAND ----------

df[df['warehouse_customer_name'].str.contains('Cargill')]

# COMMAND ----------

compare_dists(['Cargill Food Distribution - Fargo','Cargill Beef Fargo North Dakota'],12,'temp_column')
compare_dists(['Cargill Food Distribution - Fargo','Cargill Beef Fargo North Dakota'],12,'dwell_time')

# COMMAND ----------

compare_dists(['Cargill Food Distribution'],27,'temp_column')
compare_dists(['Cargill Food Distribution'],27,'dwell_time')

# COMMAND ----------

# MAGIC %md # Plots & notes for meeting

# COMMAND ----------

# MAGIC %md Seafood - most are very frozen & running through Seattle
# MAGIC 
# MAGIC Orca bay is by far highest volume & has longer dwell times & higher temps

# COMMAND ----------

facility = 94
compare_custs = [*df_seafood[df_seafood['facility_id']==facility]['warehouse_customer_name'].values]
compare_custs = ['Orca Bay Foods, LLC', 'Da Yang Seafood', 'Arctic Seafoods',
       'Pacific Sustainable Seafood', 'Westward Seafoods, Inc.',
       'Bornstein Astoria Pacific Seafoods, Inc.']
dwell_dists = get_subset_dists(compare_custs, facility, 'dwell_time')
temp_dists = get_subset_dists(compare_custs, facility, 'temp_column')

fig_dwell = ff.create_distplot(dwell_dists, compare_custs+['all'], bin_size=1)
fig_dwell.show()

# COMMAND ----------

fig_temp = ff.create_distplot(temp_dists, compare_custs+['all'], bin_size=1)
fig_temp.show()

# COMMAND ----------

# MAGIC %md companies with fresh at henderson

# COMMAND ----------

fac = 12
compare_custs = [*df_fresh[df_fresh['facility_id']==fac]['warehouse_customer_name'].values]
#plot_location_info(fac) 
#plot_fresh_at_fac(int(fac))
dwell_dists = get_subset_dists(compare_custs, fac, 'dwell_time')
temp_dists = get_subset_dists(compare_custs, fac, 'temp_column')
fig_dwell = ff.create_distplot(dwell_dists, compare_custs+['all'],bin_size=1)
fig_dwell.show()

# COMMAND ----------

fig_temp = ff.create_distplot(temp_dists, compare_custs+['all'],bin_size=1)
fig_temp.show()

# COMMAND ----------

# MAGIC %md Georgia fresh companies

# COMMAND ----------

fac = 46
compare_custs = [*df_fresh[df_fresh['facility_id']==fac]['warehouse_customer_name'].values]
dwell_dists = get_subset_dists(compare_custs, fac, 'dwell_time')
temp_dists = get_subset_dists(compare_custs, fac, 'temp_column')
fig_dwell = ff.create_distplot(dwell_dists, compare_custs+['all'],bin_size=1)
fig_dwell.show() #falcon farms does flowers

# COMMAND ----------

fig_temp = ff.create_distplot(temp_dists, compare_custs+['all'],bin_size=1)
fig_temp.show()

# COMMAND ----------

# MAGIC %md by goods

# COMMAND ----------

#idea - dwell time vs probe temp - color by good/company - who has high probe temps (fresh-ish) & long dwell times? 

# look at other probe temps besides just average/middle - variation of probe temps
# why some probe temps front/middle/back not average out to average?
# 31% of rows the avg temp is outside range of front/mid/back
