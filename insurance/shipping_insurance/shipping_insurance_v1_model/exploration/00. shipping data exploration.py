# Databricks notebook source
# MAGIC %run "./shipping_model_config"

# COMMAND ----------

link_path = os.path.join(base_dbfs_path,"hubspot_parsyl_names_ids.csv")
mapping_df = pd.read_csv(link_path)
mapping_df = mapping_df[~mapping_df['hubspot_id'].isna()][['hubspot_id','hubspot_name','hubspot_website','parsyl_company_id','parsyl_company_name']]
mapping_df.sample(10)

# COMMAND ----------

spark_shipment = (sqlContext
                  .sql("select * from prod_silver.shipment")
                  .filter(col('company_id').isin([*mapping_df['parsyl_company_id'].values]))
                 )

# COMMAND ----------

spark_shipment.groupBy('company_id','company_name','goods_category_cleaned').agg(f.count('id').alias('count')).display()

# COMMAND ----------

spark_shipment.count()

# COMMAND ----------

spark_hubspot_deal = (sqlContext
                      .sql("select * from hubspot.deal")
                      #.filter()
                     )
spark_hubspot_deal_company = (sqlContext
                      .sql('select * from hubspot.deal_company')
                      .filter(col('company_id').isin([*mapping_df['hubspot_id'].values]))
                     )
spark_hubspot_company = (sqlContext
                         .sql('select * from hubspot.company')
                         .filter(col('id').isin([*mapping_df['hubspot_id'].values]))
                        )
spark_hubspot_company.count(), spark_hubspot_deal_company.count()

# COMMAND ----------

# MAGIC %md
# MAGIC # Choose the right deal
# MAGIC 
# MAGIC most recent deal
# MAGIC 
# MAGIC should this be filtered to insurance? if they have insurance?

# COMMAND ----------

#spark_hubspot_deal_company.groupBy('company_id').agg(f.count('deal_id').alias('cnt')).sort(col('cnt').desc()).show()
from pyspark.sql import Window
w = Window().partitionBy('company_id').orderBy(col('property_closedate').desc())
deal_key = spark_hubspot_deal.select('deal_id','property_closedate')
deal_key = (spark_hubspot_deal_company
            .join(deal_key, 'deal_id', 'inner')
            .withColumn('rn', f.row_number().over(w))
            .filter(col('rn') == 1)
            .select('deal_id','company_id','property_closedate')
           )
deal_key.display()

# COMMAND ----------

spark_hubspot_company.display()

# COMMAND ----------

spark_hubspot_deal.display()

# COMMAND ----------

# MAGIC %md 
# MAGIC # Need to make a table like this : 
# MAGIC 
# MAGIC Name
# MAGIC 
# MAGIC Id
# MAGIC 
# MAGIC Country
# MAGIC 
# MAGIC deal type(s?)
# MAGIC 
# MAGIC deal date
# MAGIC 
# MAGIC shipments by gooods
# MAGIC 
# MAGIC shipments by origin
# MAGIC 
# MAGIC shipments by destination

# COMMAND ----------

# MAGIC %md
# MAGIC # Company table
# MAGIC 
# MAGIC 
# MAGIC Pull important fields from that table

# COMMAND ----------

company_fields = ['id','property_name','property_country','property_industry','property_annualrevenue','property_recent_deal_amount','property_recent_deal_close_date',
                 'property_parsyl_company_id','property_type']
company = spark_hubspot_company.select(company_fields).toPandas()
company.isna().sum() / company.shape[0]

# COMMAND ----------

company[company['property_parsyl_company_id'] =='84b6ef62-165a-11ec-bac2-2b73aaef0743']

# COMMAND ----------

# MAGIC  %md
# MAGIC # Deal table
# MAGIC 
# MAGIC  Pull relevant fields from there

# COMMAND ----------

eal_fields = ['property_closedate','property_commodity_type','deal_id','property_tiv_total_insured_value_','property_closed_reason_checkbox_',
    'property_destination_location_s_','property_mode_of_transport','property_commodity_group','property_commodity_category','property_policy_period',
    'property_domicile_of_risk','property_quoted_by_program_capacity_insurance_','property_insurance_type','property_customer_type','property_amount','property_perishable',
              'property_dealtype','deal_pipeline_id']

deal = spark_hubspot_deal.select(deal_fields).toPandas()

pipe_replace = {'4487265' : 'Insurance Sales', 'default' : 'Hardware Sales Pipeline', '112461' : 'Global Health', '12981194' : 'Trials'}
deal['deal_pipeline_id'].replace(pipe_replace,inplace=True)
deal.sample(10)

# COMMAND ----------

# MAGIC %md 
# MAGIC # Merge deal and company
# MAGIC  
# MAGIC Combine those two to get what you have so far

# COMMAND ----------

len(deal), len(company)

# COMMAND ----------

deal_key_pd = deal_key.toPandas()
deal_new = deal.merge(deal_key_pd,
                      left_on = ['deal_id', 'property_closedate'],
                      right_on = ['deal_id', 'property_closedate'],
                      how='inner'
                     )
len(deal_new)

# COMMAND ----------

deal_company = deal_new.merge(company,
                             left_on = 'company_id',
                             right_on = 'id',
                              how='inner',
                             suffixes=('_d', '_c'))
len(deal_company)

# COMMAND ----------


deal_company.isna().sum()

# COMMAND ----------

deal_company.deal_pipeline_id.value_counts()

# COMMAND ----------

deal_company[deal_company.deal_pipeline_id=='Insurance Sales']
