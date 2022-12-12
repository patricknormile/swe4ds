# Databricks notebook source
# MAGIC %pip install sentence-transformers

# COMMAND ----------

# MAGIC %pip install datasets

# COMMAND ----------

# MAGIC %pip install git+https://github.com/faustomorales/keras-ocr.git#egg=keras-ocr

# COMMAND ----------

# MAGIC %run "../../arm_config"

# COMMAND ----------

## keras ocr demo 🤪🤪
import matplotlib.pyplot as plt

import keras_ocr

# keras-ocr will automatically download pretrained
# weights for the detector and recognizer.
pipeline = keras_ocr.pipeline.Pipeline()

# Get a set of three example images
images = [
    keras_ocr.tools.read(url) for url in [
        'https://upload.wikimedia.org/wikipedia/commons/b/bd/Army_Reserves_Recruitment_Banner_MOD_45156284.jpg',
        #'https://upload.wikimedia.org/wikipedia/commons/e/e8/FseeG2QeLXo.jpg', #404 error
        'https://upload.wikimedia.org/wikipedia/commons/b/b4/EUBanana-500x112.jpg'
    ]
]

# Each list of predictions in prediction_groups is a list of
# (word, box) tuples.
prediction_groups = pipeline.recognize(images)

# Plot the predictions
fig, axs = plt.subplots(nrows=len(images), figsize=(20, 20))
for ax, image, predictions in zip(axs, images, prediction_groups):
    keras_ocr.tools.drawAnnotations(image=image, predictions=predictions, ax=ax)

# COMMAND ----------

# nlp example with roberta https://github.com/parsyl/data-team/blob/f2cb6b6b3d2d83716210b04793600ac73d96d53b/insurance/lineage/phase1/05-commodity-nlp-modeling.py
from datasets import Dataset
#train_ds = Dataset.from_pandas(train_data)
#test_ds = Dataset.from_pandas(test_data)

# COMMAND ----------

from transformers import RobertaTokenizerFast, RobertaForSequenceClassification

#See below analysis to find max length of tokenizer. Max was 67, average was 20. Use 60 so that we're not making an unnecessarily large model. Will cut off a few but I think the time gains are worth it.
#tokenizer = RobertaTokenizerFast.from_pretrained('roberta-base',max_length=60)
#model = RobertaForSequenceClassification.from_pretrained('roberta-base', num_labels=8)

from dbenv import public_url
public_url2 = lambda *x : public_url(*x).replace('%2B','+')

import PyPDF2
bronze_path_root = '/dbfs/tables/prod_bronze/parsyl/prod_bronze/arm/web_portal'

def read_pdf_text(client,siniestro,file_name) : 
    """
    read pdf text
    client - string like 'client_###'
    siniestro - string (claim) like 'siniestro_###'
    file_name - string like 'Survey+report.pdf'
    """
    with open(os.path.join(bronze_path_root,client,siniestro,file_name), 'rb') as file : 
        pdf = PyPDF2.PdfFileReader(file)
        n = pdf.numPages
        pgs = [pdf.getPage(i).extractText() for i in range(n)]
    return pgs
x=read_pdf_text('client_143','siniestro_1763','Survey+report.pdf')
len(x)
#x=read_pdf_text('client_105','siniestro_1354','Preliminary+report+NAM23920LS.pdf')
public_url2('arm','client_143','siniestro_1763','Survey+report.pdf')
public_url2('arm','client_99','siniestro_1392','Survey+.pdf')
public_url2('arm','client_105','siniestro_1354','Preliminary+report+NAM23920LS.pdf'),public_url2('arm','client_105','siniestro_1354','Trip+Report+MSDU9049001.pdf')
# this kind of survey is not being captured 
#public_url2('arm','client_14','siniestro_83','Survey+report.pdf')


# COMMAND ----------

keras_ocr.tools.read(os.path.join(bronze_path_root,'client_105','siniestro_1354','Preliminary+report+NAM23920LS.pdf'))

# COMMAND ----------

# MAGIC %md # Goal
# MAGIC Build a classifier on "ESTADO" based on survey report conclusion text
# MAGIC 
# MAGIC  - find survey report if exists
# MAGIC  - find conclusion if exists
# MAGIC  - use conclusion text to generate feature space
# MAGIC  - train classifier (transformer?) on text 
# MAGIC  - use SHAP to find important features in conclusion (keywords) that influence prediction

# COMMAND ----------

def find_conclusion_pages(text_list) : 
    """
    given a list from `read_pdf_text`, find what page the conclusion is on & try to find the paragraph following
    """
    conc_pages = [i 
                  for i,x in enumerate(text_list) 
                  if 'conclusion' in x.lower()
                  or 'claim by consignee' in x.lower()
                 ]
    return conc_pages

def find_conclusion_text(text_list) : 
    """
    find text after conclusion but up to "signed by" or "this report" 
    (may need more keywords for stopping) 
    """
    pages = find_conclusion_pages(text_list)
    n = len(pages) 
    if n == 1 : 
        text = text_list[pages[0]]
        text_after_conc = text[re.search(r'(conclusion)|(claim by consignee)',text.lower()).end():]
        stops = r"(signed by)|(this report)|(\nattachment:  \n \n1.)"
        ends = re.search(stops,text_after_conc.lower())
        if ends is None : 
            ind = -1
        else : 
            ind = ends.start()
        text_out = text_after_conc[:ind]
        return text_out

def get_all_text(text_list) : 
    """
    just grab all the text
    """
    return '\n'.join(text_list)


def find_survey_report(client, siniestro,) : 
    """
    search file path to see if a file matches "survey report"
    """
    pdf_files = [x.name 
                 for x in dbutils.fs.ls(os.path.join(bronze_path_root[5:],client,siniestro))
                 if x.name.endswith('.pdf')]
    report_files = [x for x in pdf_files if 'report' in x.lower() or 'survey' in x.lower()]
    return report_files
find_survey_report('client_105','siniestro_1354')
t=find_conclusion_text(x)
t


def get_text(client, siniestro, files) : 
    """
    function merging all functionality above to take client & claim, then find the pdf, read the text,
    and find the conclusion (hopefully). ideally there will be a lot of usable examples at the end
    then wrap this in a spark udf to apply to dataframe
    """
    survey_list = files
    if survey_list is None : 
        return
    if len(survey_list) == 1 : 
        survey_file = survey_list[0]
    else : 
        survey_files = [x for x in survey_list if ('survey' in x.lower() or 'prelim' in x.lower()) and 'fotos' not in x.lower() and 'sales' not in x.lower()]
        if survey_files is None : 
            return
        if len(survey_files) == 1 : 
            survey_file = survey_files[0]
        elif len(survey_files) > 1 : 
            # sorted, so just take first, why not
            survey_file = survey_files[0]          
            #old
            #err = f"Multiple survey reports possible. {', '.join(survey_files)}"
            #raise ValueError(err)
        else : 
            return
    
    try : 
        pdf_texts = read_pdf_text(client, siniestro, survey_file)
    except : 
        pdf_texts = None
    if pdf_texts is not None : 
        try : 
            #out_text = find_conclusion_text(pdf_texts)
            out_text = get_all_text(pdf_texts)
        except : 
            raise ValueError(f"Problem with {client,siniestro,survey_file}")
        return out_text
find_survey_spark = udf(find_survey_report, ArrayType(StringType()))
get_text_spark = udf(get_text, StringType())

# COMMAND ----------

def string_split(x, i) : 
    return x.split('/')[i]
ss_udf = udf(string_split, StringType())
"""pdfs = {
    (c, s) :  
    [x.name 
     for x in dbutils.fs.ls(os.path.join(bronze_path_root[5:],c,s))
     if x.name.endswith('.pdf')]
    for c in [clnt.name for clnt in dbutils.fs.ls(bronze_path_root[5:])]
        for s in [sin.name for sin in dbutils.fs.ls(os.path.join(bronze_path_root[5:],c))]
}
pdfs"""
docs_ref = (
    sql("""
        select * from prod_bronze.arm_claims_document_links_raw where extension = '.pdf'
        and (lower(file_final) like '%survey%' or lower(file_final) like '%report%')
    """)
    .withColumn('client', f.concat(lit('client_'),col('client')))
    .withColumn('siniestro', f.concat(lit('siniestro_'),col('claim')))
    .withColumn('file', ss_udf(col('path_to_save'),lit(-1)))
    .repartition('client','siniestro')
    .sortWithinPartitions(col('Fecha').desc(),col('Hora').desc())
    .select('client','siniestro','file')
    .groupBy('client','siniestro')
    .agg(f.collect_set('file').alias('files'))
)
docs_ref.display()

# COMMAND ----------

# MAGIC %md 
# MAGIC ## Get pdf text for each claim (if possible)

# COMMAND ----------

dbutils.widgets.dropdown('Re-create claims','n',['n','y'])
redo = dbutils.widgets.get('Re-create claims')=='y'
if redo : 
    fields = ['client_member','vessel_clean','operator_clean','POL_clean','product','POD','Causa_Probable_','Contenedor_','B_L___AWD_','Cliente_','ACCIONES','CLIENTE','ESTADO']
    claims_df = (
        sql('select * from prod_bronze.arm_claims_complete_cleaned')
        .select(fields)
        .withColumn('client', f.concat(lit('client_'),ss_udf(col('ACCIONES'),lit(2))))
        .withColumn('siniestro', f.concat(lit('siniestro_'),ss_udf(col("ACCIONES"),lit(4))))
        .join(docs_ref, ['client','siniestro'])
        .withColumn('conclusion_text', get_text_spark(col('client'),col('siniestro'),col('files')))
    )
    claims_df.write.format('parquet').mode('overwrite').save(os.path.join(tables_dir,'claim_survey_summary_text_table'))
claims_df = spark.read.parquet(os.path.join(tables_dir,'claim_survey_summary_text_table'))

# COMMAND ----------

def public_url3(*args) : 
    larg = args[-1]
    farg = args[:-1]
    return [public_url2(*farg,x) for x in larg]
public_url3('arm','client_102','siniestro_1065',["Revised+PRELIMINARY+REPORT+UKI05520MDE+1.0.pdf", "Preliminary+report+.pdf", "PRELIMINARY+REPORT+UKI05520MDE.pdf"])

# COMMAND ----------

claims_df.display()#.withColumn('url',url(lit('arm'),col('client'),col('siniestro'),col('files'))).display()

# COMMAND ----------

claims_df.withColumn('text_is_null',col('conclusion_text').isNull()).groupBy('text_is_null').agg(f.count('ESTADO')).display()

# COMMAND ----------

try: dataset.unpersist()
except: pass
dataset = (claims_df
           .filter((col('conclusion_text').isNotNull())&(f.regexp_extract(col('conclusion_text'),"\w{4,}",0) != ''))
           .withColumn('conclusion_text', f.regexp_replace('conclusion_text','\d',''))
           .cache() 
          )
dataset.count()

# COMMAND ----------

# MAGIC %md # Simple model
# MAGIC 
# MAGIC Fit simple model on text data to see if you can find features (words) meaningful to status
# MAGIC 
# MAGIC Use TF IDF features

# COMMAND ----------

from pyspark.ml import Pipeline
from pyspark.ml.feature import HashingTF, IDF, StopWordsRemover, Tokenizer, Word2Vec
from pyspark.sql.types import FloatType
from sklearn.feature_extraction import text



stopwords = list(text.ENGLISH_STOP_WORDS.union({'dp','group','hdi','invoice','page','bank'}))

# Tokenize into words
tokenizer = Tokenizer(inputCol="conclusion_text", outputCol="tokenized")
# Remove stopwords
remover = StopWordsRemover(inputCol=tokenizer.getOutputCol(), outputCol="filtered", stopWords=stopwords)
# Compute term frequencies and hash into buckets
hashing_tf = HashingTF(inputCol=tokenizer.getOutputCol(), outputCol="hashed", numFeatures=1000)
# Convert to TF-IDF
idf = IDF(inputCol=hashing_tf.getOutputCol(), outputCol="features")

pipeline = Pipeline(stages=[tokenizer, remover, hashing_tf, idf])
pipeline_model = pipeline.fit(dataset)

# need array of float, not Spark vector, for pandas later
tolist_udf = udf(lambda v: v.toArray().tolist(), ArrayType(FloatType()))
featurized1_df = (pipeline_model
                  .transform(dataset)
                  .select("client","siniestro", "conclusion_text", "features", "ESTADO")
                  #.withColumn("features", tolist_udf("features"))
                  .withColumn("label", 
                              f.when(col('ESTADO')=='Finalizado',lit(0)).\
                              when(col('ESTADO')=='Judicial',lit(1)).\
                              when(col('ESTADO')=='Siniestro',lit(2)).\
                              when(col('ESTADO')=='Recupero',lit(3)).\
                              when(col('ESTADO')=='Pagado',lit(4))
                             )
                 )

featurized1_df.display()

from pyspark.ml.classification import NaiveBayes, NaiveBayesModel

train, test = featurized1_df.randomSplit([0.65, 0.35],seed=841449)

nb = NaiveBayes(featuresCol='features',labelCol='label',)
nb_model = nb.fit(train)
result = nb_model.transform(test)
predictions = result.prediction
probability = result.probability
result.display()

# COMMAND ----------

print(f"accuracy : {result.filter(col('label')==col('prediction')).count() / result.count()}") #not terrible, not great though

# COMMAND ----------

test_results = result.drop('features').toPandas()
test_results['label'].value_counts(), test_results['prediction'].value_counts()

# COMMAND ----------

train.toPandas()['label'].value_counts()

# COMMAND ----------

from sklearn.metrics import classification_report, confusion_matrix
print(classification_report(test_results['label'],test_results['prediction']))
print(confusion_matrix(test_results['label'],test_results['prediction'])) # what is up with 4?

# COMMAND ----------

from sklearn.naive_bayes import MultinomialNB
# spark ml kinda sucks & i don't wanna use it anymore

featurized_df = (pipeline_model
                  .transform(dataset)
                  .select("client","siniestro", "conclusion_text", "features", "ESTADO")
                  .withColumn("features", tolist_udf("features"))
                  .withColumn("label", 
                              f.when(col('ESTADO')=='Finalizado',lit(0)).\
                              when(col('ESTADO')=='Judicial',lit(1)).\
                              when(col('ESTADO')=='Siniestro',lit(2)).\
                              when(col('ESTADO')=='Recupero',lit(3)).\
                              when(col('ESTADO')=='Pagado',lit(4))
                             )
                 )
train, test = featurized_df.randomSplit([0.65, 0.35],seed=881449)
train_pd, test_pd = train.select('features','label').toPandas(), test.select('features','label').toPandas()
#def 
np.stack(train_pd['features'].to_numpy()).shape

# COMMAND ----------

import shap

# COMMAND ----------

# MAGIC %md 
# MAGIC # Topic Modeling
# MAGIC 
# MAGIC https://towardsdatascience.com/topic-modeling-with-bert-779f7db187e6
# MAGIC use this as a guide, topic model with c-tf-idf on each class (5). no need to cluster

# COMMAND ----------

from sentence_transformers import SentenceTransformer
model = SentenceTransformer('distilbert-base-nli-mean-tokens')
#embeddings = model.encode(dataset.toPandas()['conclusion_text'], show_progress_bar=True) # might be too big (whole document) consider breaking into chunks/paragraphs

# COMMAND ----------

from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import MinMaxScaler
df = dataset.withColumn("label", 
                              f.when(col('ESTADO')=='Finalizado',lit(0)).\
                              when(col('ESTADO')=='Judicial',lit(1)).\
                              when(col('ESTADO')=='Siniestro',lit(2)).\
                              when(col('ESTADO')=='Recupero',lit(3)).\
                              when(col('ESTADO')=='Pagado',lit(4))
                             ).toPandas()
#X_train, X_test, y_train, y_test = train_test_split(embeddings, df['label'], test_size=0.35, random_state=400667)
#(X_train.shape, X_test.shape, y_train.shape, y_test.shape)

#mm = MinMaxScaler() # can't contain negative values
#mm.fit(X_train)
#X_train_s = mm.transform(X_train)
#X_test_s = mm.transform(X_test)

#nb_emb = MultinomialNB()
#nb_emb.fit(X_train_s, y_train)
#y_pred = nb_emb.predict(X_test_s)
# this actually does worse :( maybe because you didn't remove stopwords or something
#print(accuracy_score(y_test,y_pred))
#print(classification_report(y_test,y_pred))
#print(confusion_matrix(y_test,y_pred))

# COMMAND ----------

# MAGIC %md 
# MAGIC # Class level tfidf

# COMMAND ----------

from sklearn.feature_extraction.text import TfidfVectorizer

docs_per_topic = df.groupby(['label'], as_index = False).agg({'conclusion_text': ' '.join})
from sklearn.feature_extraction.text import CountVectorizer

def c_tf_idf(documents, m, ngram_range=(1, 1)):
    count = CountVectorizer(ngram_range=ngram_range, stop_words=stopwords).fit(documents)
    t = count.transform(documents).toarray()
    w = t.sum(axis=1)
    tf = np.divide(t.T, w)
    sum_t = t.sum(axis=0)
    idf = np.log(np.divide(m, sum_t)).reshape(-1, 1)
    tf_idf = np.multiply(tf, idf)

    return tf_idf, count
  
tf_idf, count = c_tf_idf(docs_per_topic.conclusion_text.values, m=len(df))
#vecs = [TfidfVectorizer(stop_words=stopwords)]*5
#for i, vec in enumerate(vecs) : 
#    data = df[df['label']==i]
#    vec.fit(df['conclusion_text'])
def extract_top_n_words_per_topic(tf_idf, count, docs_per_topic, n=20):
    words = count.get_feature_names()
    labels = list(docs_per_topic.label)
    tf_idf_transposed = tf_idf.T
    indices = tf_idf_transposed.argsort()[:, -n:]
    top_n_words = {label: [(words[j], tf_idf_transposed[i][j]) for j in indices[i]][::-1] for i, label in enumerate(labels)}
    return top_n_words

def extract_topic_sizes(df):
    topic_sizes = (df.groupby(['label'])
                     .Doc
                     .count()
                     .reset_index()
                     #.rename({"Topic": "Topic", "Doc": "Size"}, axis='columns')
                     .sort_values("Size", ascending=False))
    return topic_sizes

top_n_words = extract_top_n_words_per_topic(tf_idf, count, docs_per_topic, n=20)
#topic_sizes = extract_topic_sizes(df); 
for k in top_n_words : 
    print(k, top_n_words[k][:10],'\n')
# what are all these nonsense words? 

# COMMAND ----------

# MAGIC %md
# MAGIC #Sklearn naive bayes

# COMMAND ----------

add = ['report',
 'shipper',
 'vessel',
 'chile',
 'variety',
 'container',
 'associated',
 'condition',
 'survey',
 'number',
 'subject',
 'pallets',
 'boxes',
 'received',
 'documents',
 'cargo',
 'carrier',
       'lading',
       'arrival',
       'arrived',
       'received',
       'spa',
 'risk',
       'port',
       'transit','packing','place','consignment','findings','kg','account','management','voyage','surveyor','information','delivery',
 'date',
 'pallet',
 'total',
 'consignee',
 'inspection']
stopwords += add
stopwords = list(set(stopwords))#could also do ngram range (1,2) maaaaaybe
vecs = {i:TfidfVectorizer(stop_words=stopwords).fit(df[df['label']==i]['conclusion_text']) for i in range(5)}

# COMMAND ----------

mapping = {0:'finalized',1:'judicial',2:'claim in process',3:'recuperation',4:'paid'}
for j in range(5) : 
    y=vecs[j].idf_.argsort()[:12]
    x=vecs[j].get_feature_names()
    #y=[3246, 10528,  2795,  4183,  9343,  7348]
    print(mapping[j], [x[i] for i in y], '\n')

# COMMAND ----------

# MAGIC %md
# MAGIC ideas 
# MAGIC - Bill of lading, augment data we have
# MAGIC - get time temperature graphs so we have more
# MAGIC - cause of loss
# MAGIC - side benefit of learning about ocr & such

# COMMAND ----------

X_train, X_test, y_train, y_test = train_test_split(df['conclusion_text'], df['label'], test_size=0.35, random_state=400667)
print(X_train.shape, X_test.shape, y_train.shape, y_test.shape)
vec = TfidfVectorizer(stop_words=stopwords).fit(X_train)
X_train_v = vec.transform(X_train)
X_test_v = vec.transform(X_test)
nb = MultinomialNB()
nb.fit(X_train_v, y_train)
y_pred = nb.predict(X_test_v)
print(accuracy_score(y_test,y_pred))
print(classification_report(y_test,y_pred))
print(confusion_matrix(y_test,y_pred))

# COMMAND ----------

# MAGIC %md ### use shap to see if any pairs pop out

# COMMAND ----------

import shap
#masker = shap.maskers.Text(tokenizer=r"\W+")
n = X_test_v.shape[0]
ids = np.random.choice(np.arange(n),size=5, replace=False)

sample = X_test_v[ids,:]
explainer = shap.KernelExplainer(nb.predict, sample)
shap_values = explainer.shap_values(sample)
shap.plots.beeswarm(shap_values)
#Fatal error: The Python kernel is unresponsive. 
#maybe do 5?

# COMMAND ----------

shap.summary_plot(shap_values, sample, plot_type="bar")

# COMMAND ----------

[vec.get_feature_names()[i] for i in [10394,11610,10560,11508,16512,15477]]
