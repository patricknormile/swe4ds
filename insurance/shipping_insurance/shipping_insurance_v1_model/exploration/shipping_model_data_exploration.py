# Databricks notebook source
# MAGIC %run "./shipping_model_config"

# COMMAND ----------

# MAGIC %md #Mapping of ID's from Hubspot to Parsyl

# COMMAND ----------

display_all = True

link_path = os.path.join(base_dbfs_path,"hubspot_parsyl_names_ids.csv")
mapping_df = pd.read_csv(link_path)
mapping_df = mapping_df[~mapping_df['hubspot_id'].isna()][['hubspot_id','hubspot_name','hubspot_website','parsyl_company_id','parsyl_company_name']]

# COMMAND ----------

mapping_df.dtypes

# COMMAND ----------

mapping_df['hubspot_id'] = mapping_df['hubspot_id'].astype(np.int64)

# COMMAND ----------

mapping_df.sample(10)

# COMMAND ----------

mapping_df.dtypes

# COMMAND ----------

len(mapping_df['hubspot_id'].unique()) / mapping_df['hubspot_id'].shape[0], len(mapping_df['parsyl_company_id'].unique()) / mapping_df['parsyl_company_id'].shape[0]

# COMMAND ----------

hubspotDups , parsylDups = find_dups_pd(mapping_df, ['hubspot_id']), find_dups_pd(mapping_df, ['parsyl_company_id'])

mapping_df[mapping_df['hubspot_id'].isin(hubspotDups['hubspot_id'])], mapping_df[mapping_df['parsyl_company_id'].isin(parsylDups['parsyl_company_id'])]

# COMMAND ----------

# MAGIC %md # Load spark dataframes for hubspot deal and shipments

# COMMAND ----------

# MAGIC %md ## Deal table
# MAGIC 
# MAGIC This may not be the right table, company could have multiple deals

# COMMAND ----------

def get_counts(df, field, limit=None) : 
    #function for counting up instances of values by field
    aggdf = unique_idx_spark(df, field) 
    aggpd = aggdf.toPandas()
    if limit is not None : 
        aggpd = aggpd.head(limit)
    
    print("\n"*3)
    print(f"Top values for {field}")
    print("\n")
    print(aggpd)

# COMMAND ----------

spark_deal = sqlContext.sql("select * from hubspot.deal")
def cat_fields_report(table, limit=20) :
    #repeat get_counts on all string/boolean type fields
    flds_you_want = [x.name for x in table.schema.fields if isinstance(x.dataType, StringType) or isinstance(x.dataType, BooleanType)]
    for fld in flds_you_want : 
        get_counts(table, fld, limit=limit)
        
cat_fields_report(spark_deal, limit=20)

# COMMAND ----------

if display_all : 
    spark_deal.display()

# COMMAND ----------

# MAGIC %md ## Deal Company
# MAGIC 
# MAGIC Key for deal/company hierarchy (but not unique, brokers might be attached to deal as well?)

# COMMAND ----------

spark_deal_company = sqlContext.sql('select * from hubspot.deal_company')
dup_deals = unique_idx_spark(spark_deal_company, ['deal_id'])
if display_all : 
    dup_deals.display()

# COMMAND ----------

dup_comp = unique_idx_spark(spark_deal_company, ['company_id'])
if display_all : 
    dup_comp.display()

# COMMAND ----------

if display_all : 
    spark_deal_company.join(dup_deals, 'deal_id').display()

# COMMAND ----------

# MAGIC %md ## Company Table
# MAGIC 
# MAGIC still not perfect, doesn't have goods that you need

# COMMAND ----------

spark_company = sqlContext.sql('select * from hubspot.company')
unq_comp_id = unique_idx_spark(spark_company, ['id'])
if display_all : 
    unq_comp_id.display()

# COMMAND ----------

unique_idx_spark(spark_company, ['property_parsyl_company_id']).display()

# COMMAND ----------

if display_all : 
    spark_company.display()

# COMMAND ----------

# MAGIC %md 
# MAGIC ## Parsyl data
# MAGIC ### The data in hubspot is not populated for hardware sales, and we will need it
# MAGIC 
# MAGIC instead, rely on parsyl data for shipments

# COMMAND ----------

spark_shipment = sqlContext.sql("select * from prod_silver.shipment")

cat_fields_report(spark_shipment)

# COMMAND ----------

if display_all : 
    spark_shipment.display()

# COMMAND ----------

# MAGIC %md # Filter dataframes to only those with ID's in mapping
# MAGIC 
# MAGIC this filters out a lot of the data

# COMMAND ----------

# Company filter
def filter_ids(spark_df, spark_field, mapping_field) : 
    filter_ids = mapping_df[mapping_field].values.tolist()
    df_filtered = (spark_df
                   .filter(col(spark_field).isin(filter_ids))
                  )
    compare_filtered_count(spark_df, df_filtered)
    return df_filtered

def compare_filtered_count(spark_df, df_filtered) : 
    print(spark_df.count())
    print(df_filtered.count())
    
company_filtered = filter_ids(spark_company, 'id', 'hubspot_id')

# COMMAND ----------

# Shipment filter
try : 
    shipment_filtered.unpersist()
except : 
    pass
shipment_filtered = filter_ids(spark_shipment, 'company_id', 'parsyl_company_id').cache()

# COMMAND ----------

#unique_idx_spark(company_filtered,['id']).display() ## Query returned no results

get_counts(shipment_filtered, ['company_id','company_name'])

# COMMAND ----------

cat_fields_report(shipment_filtered, limit=15)

# COMMAND ----------

# MAGIC %md # Count up instances of values by company

# COMMAND ----------

# MAGIC %md ### Shipment side

# COMMAND ----------

def reverse_sort_dict(in_dict) : 
    # doesn't seem to be working well with spark fields even after passing it through udf
    out_dict = dict(sorted(in_dict.items(), key=lambda item: item[1])[::-1])
    return out_dict

reverse_sort_dict_func = udf(reverse_sort_dict, MapType(keyType = StringType(), valueType = IntegerType()))

def calc_field_counts_by_val(df, gf_outer : str, gf_inner : str, count_field = 'id') : 
    '''
    take in a spark dataframe and count how many instances of each value appear by grouping
    df - spark dataframe (for example, shipments)
    gf_outer - the group you want to see all counts by (example, company)
    gf_inner - the field you want to count instances by (for example, goods)
    count_field - needs to be entered so function knows what to count. can be any arbitrary field in dataframe other than grouping fields
    returns - summary of counts by group
    '''
    
    gbdf0 = (df
             .groupBy(gf_outer, gf_inner)
             .agg(f.count(count_field).alias('count'))
            )
    
    newcol = gf_inner + '_count'
    gbdf1 = (gbdf0
             .na.fill('na')
             .groupBy(gf_outer)
             .agg(
                 f.collect_list(col(gf_inner)).alias('key'),
                 f.collect_list(col('count')).alias('value'),
                 f.sum('count').alias('totalCount')
             )
             .sort(col('totalCount').desc())
             .withColumn(newcol, reverse_sort_dict_func(f.map_from_arrays('key','value'))) # not working
             .drop('key','value')
            )
    return gbdf1

calc_field_counts_by_val(shipment_filtered, 'company_name', 'goods_category_cleaned').display()

# COMMAND ----------

calc_field_counts_by_val(shipment_filtered, 'company_name', 'goods').display()

# COMMAND ----------

# MAGIC %md ### Company side
# MAGIC 
# MAGIC Just ignore for now that there may be 1-many joins :)

# COMMAND ----------

company_deal = company_filtered.join(spark_deal_company, company_filtered['id'] == spark_deal_company['company_id']) # has duplicates
company_deal_enh = company_deal.join(spark_deal, company_deal['deal_id'] == spark_deal['deal_id'])
calc_field_counts_by_val(company_deal_enh, 'property_name','property_commodity_group').display()

# COMMAND ----------

calc_field_counts_by_val(company_deal_enh, 'property_name','property_commodity').display()

# COMMAND ----------

calc_field_counts_by_val(company_deal_enh, 'property_name','property_commodity_type').display()

# COMMAND ----------

calc_field_counts_by_val(company_deal_enh, 'property_name','property_commodity_category').display()
