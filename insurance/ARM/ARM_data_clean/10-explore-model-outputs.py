# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

tables = ['parsyl.prod_bronze.arm_match_df_based_on_svm_probas',
'parsyl.prod_bronze.arm_match_df_based_on_lr_probas',
'parsyl.prod_bronze.arm_match_df_based_on_dt_probas',
'parsyl.prod_bronze.arm_match_df_based_on_average_proba']
table = 'parsyl.prod_bronze.arm_match_df_consolidated'
names = ['svm_probas','lr_probas','dt_probas','average_proba']
tbls_raw = {nm:spark.read.format('delta').table(table).filter(col('model')==lit(nm)) for nm in names}

# COMMAND ----------

tbls_raw['svm_probas'].display()

# COMMAND ----------

def gb_display(lookup, gb_fields, ) :
    """
    group by a set of fields and agg, show output to compare
    """
    df = tbls_raw[lookup]
    outdf = (df
     #.withColumn('any_claim',f.when(col('clm_line_counter_All')>0,lit(1)).otherwise(lit(0)))
     .withColumn('any_claim',f.when((col('clm_line_counter_Pagado')>0) | (col('clm_line_counter_Recupero')>0),lit(1)).otherwise(lit(0)))
     .groupby(gb_fields)
     .agg(
         #f.sum('clm_line_counter_Finalizado').alias('clm_line_counter|Finalizado'),
         #f.sum('clm_line_counter_Judicial').alias('clm_line_counter|Judicial'),
         #f.sum('clm_line_counter_Pagado').alias('clm_line_counter|Pagado'),
         #f.sum('clm_line_counter_Recupero').alias('clm_line_counter|Recupero'),
         #f.sum('clm_line_counter_Siniestro').alias('clm_line_counter|Siniestro'),
         #f.sum('clm_line_counter_All').alias('clm_line_counter|All'),
         f.sum('any_claim').alias('has_claim'),
         f.count('shipments_included').alias("row_count"),
         f.sum('Emb').alias('Emb'),
         f.sum('ship_line_count').alias('ship_line_count')
     )
     .withColumn('rough_rate',col('has_claim')/col('Emb')) # shipment counted as embarque
     .withColumn('rough_rate_2',col('has_claim')/col('row_count')) #shipment counted as match on all
     .withColumn('source',lit(lookup))
     .sort(col('emb').desc())
    )
    return outdf
dfs=[]
for nm in names :
    df = gb_display(nm,['product'])
    dfs.append(df)
    df.display()

# COMMAND ----------

# MAGIC %md # observations
# MAGIC
# MAGIC Plum should be a stone fruit 😑
# MAGIC
# MAGIC fixed nectarine issue (one claim :| )
# MAGIC
# MAGIC Ideal stone fruit breakdown :
# MAGIC  - Cherries (low ethylene producing & low sensitivity)
# MAGIC  - Nectarines (high ethylene producing & low sensitivity)
# MAGIC  - All others (high ethylene producing & high sensitivity)
# MAGIC    - peaches
# MAGIC    - plums
# MAGIC    - etc.
# MAGIC
# MAGIC But due to clarity of data, this is the best you can get:
# MAGIC  - cherries
# MAGIC  - plums
# MAGIC  - all other
# MAGIC    - peaches
# MAGIC    - nectarines
# MAGIC    - etc.
# MAGIC
# MAGIC what about avocado/frozen avocado? do they match? (separate category for Avocados, frozen avocados in shipments (small) but only "avocados" in claims)
# MAGIC
# MAGIC what about citrus? do they all match? (CLEMENTINES, LEMONS, ORANGES, TANGERINES), shipment is citrus (except a few frozen orange pulp, claims broken out by fruit)
# MAGIC
# MAGIC Less common products have fewer claims - are their claims stolen by bigger categories? Melons, kiwis, cabbage, etc.

# COMMAND ----------

new_dfs = [df.select('product', col('rough_rate').alias('rough_rate_'+s), col('rough_rate_2').alias('rough_rate_2_'+s))
           for df, s in zip(dfs, names)]
compare_df = reduce(lambda x,y : x.join(y, 'product','inner'), new_dfs).toPandas().set_index('product')
(compare_df.loc[['grape','pineapple','apple','cherry','citrus','blueberry','pear','stone fruit','walnut','kiwifruit','avocado','plum']]
 .sort_values('rough_rate_2_average_proba',ascending=False)
)

# COMMAND ----------

for nm in names :
    df = gb_display(nm,['POL_clean'])
    #dfs.append(df)
    df.display()

# COMMAND ----------

for nm in names :
    df = gb_display(nm,['shipper_clean'])
    dfs.append(df)
    df.display()

# COMMAND ----------

# MAGIC %md #Smaller fruit categories

# COMMAND ----------

# MAGIC %sql
# MAGIC
# MAGIC select R.Fruta_, L.ESTADO, L.CLIENTE, L.NAVE, L.OPERADOR, R2.MIEMBRO, L.ID_ARM
# MAGIC from parsyl.prod_bronze.arm_claims_web_basic_raw L
# MAGIC join parsyl.prod_bronze.arm_claims_web_adtl_raw R
# MAGIC   on L.full_link = R.index
# MAGIC join parsyl.prod_bronze.arm_clients_raw R2
# MAGIC   on split(substr(L.full_link,26,length(L.full_link)-26 -1 -12),'/')[2] = split(R2.ACCIONES, '/')[2]
# MAGIC where R.ETA_POD_ between '01/25/2021' and '12/31/2021'
# MAGIC and (upper(Fruta_) like '%KION%' or upper(Fruta_) like '%MANGO%' or upper(Fruta_) like '%MELON%')
# MAGIC and R2.MIEMBRO != 'Tercero'

# COMMAND ----------

# MAGIC %md none of the mango shipments seem to match to any of those claims
# MAGIC
# MAGIC could do more work on cantaloupes but not a very big category so not much to gain
