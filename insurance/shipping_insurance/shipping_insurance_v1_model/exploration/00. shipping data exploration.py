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

company_fields = ['id','property_name','property_country','property_industry','property_annualrevenue','property_recent_deal_amount','property_recent_deal_close_date',
                 'property_parsyl_company_id']
company = spark_hubspot_company.select(company_fields).toPandas()
company.isna().sum() / company.shape[0]

# COMMAND ----------

company[company['property_parsyl_company_id'] =='84b6ef62-165a-11ec-bac2-2b73aaef0743']

# COMMAND ----------

deal_fields = ['property_closedate','property_commodity_type','deal_id','property_tiv_total_insured_value_','property_closed_reason_checkbox_',
    'property_destination_location_s_','property_mode_of_transport','property_commodity_group','property_commodity_category','property_policy_period',
    'property_domicile_of_risk','property_quoted_by_program_capacity_insurance_','property_insurance_type','property_customer_type','property_amount','property_perishable']

deal = spark_hubspot_deal.select(deal_fields).toPandas()
