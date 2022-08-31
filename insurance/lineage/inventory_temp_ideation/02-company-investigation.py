# Databricks notebook source
# MAGIC %run "./lineage-config"

# COMMAND ----------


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
    
facility_lookup = customer_facility_metrics.select('facility_id','facility_name','name','state').distinct().toPandas()
facility_lookup = facility_lookup.set_index('facility_id')    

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

fresh_companies = (
    fresh_customer_inventory
    .groupBy('warehouse_customer_name')
    .agg(f.mean('good_is_fresh').alias('fresh_rate'),f.sum('quantity').alias('q'))
    .filter((col('fresh_rate') > 0.5) & (col('q') > 10000))
    .sort(col('q').desc())
    .toPandas()
)

df = (customer_facility_metrics
      .sort(col('row_count_custfac').desc())
      .select('facility_id','warehouse_customer_name')
      #.dropDuplicates(['warehouse_customer_name'])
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
    
fac_list = np.unique(df_fresh['facility_id'].values)
for fac in fac_list : 
    plot_location_info(fac) 
    plot_fresh_at_fac(int(fac))

# COMMAND ----------

dairy_companies =  ['Aurora Dairy Frozen',
 'Aurora Organic Dairy',
 'DFA Dairy Brands LLC, Rockford',
 'Darigold-Milk',
 'Heritage Farms Dairy',
 'Jackson Hutch Dairy',
 'Saputo Dairy Foods Usa, LLC',
 'Scott Bros. Dairy, Inc.',
 'Sommer Maid Creamery Inc',
 'The Icelandic Milk and Skyr Corporation',
 'Turkey Hill Dairy']
def display_table(companies) : 
    """
    show table same as above limited to companies you want
    """
    df_want = df[df['warehouse_customer_name'].isin(companies)]
    spark_df = spark.createDataFrame(df_want)
    (customer_facility_metrics
     .join(spark_df, ['facility_id','warehouse_customer_name'],'inner')
     .select(cols_want)
     .sort(col('quantity_custfac').desc())
    ).display()
display_table(dairy_companies)

# COMMAND ----------

non_dairy_milk_companies = ['Whitewave Foods Co','Danone North America, LLC','SmithFoods Inc','Coca Cola Company','Flavormine, Inc.']

display_table(non_dairy_milk_companies)

# COMMAND ----------

#boardman onions probably frozen
display_table(produce_fresh)

# COMMAND ----------

# MAGIC %md
# MAGIC 
# MAGIC # Notes from 7/26 meeting
# MAGIC 
# MAGIC albertsons/kroger compare
# MAGIC 
# MAGIC five of them, any customer
# MAGIC 
# MAGIC frozen - everyone just considers this perishable
# MAGIC 
# MAGIC *goal* show better to use lineage - how to show it is better?
# MAGIC 
# MAGIC 3 biggest clients, 3 ones that i wanna use cover the country, good mix of fresh & frozen (assumption is frozen is better than fressh)
# MAGIC 
# MAGIC time it is in there
# MAGIC 
# MAGIC warehouses - any bad fluctuation? check time series 
# MAGIC 
# MAGIC *goal* what additional data do we want? what do we want to ask for

# COMMAND ----------

#to find big customers
customer_totals = (
    cleaned_inventory
    .withColumn('warehouse_customer_name',
                f.when(col('warehouse_customer_name').like('General Mills%'), lit('General Mills, Inc.'))
                .when(col('warehouse_customer_name').like('Nestle%'), lit('Nestle'))
                .when(col('warehouse_customer_name')=='Lactalis American Group, Inc. dba Stonyfield Farm, Inc./PO 4503022568', lit('Lactalis American Group, Inc.'))
                .when(col('warehouse_customer_name').like('%J&J Snack%'), lit('J&J Snack Foods Corp.'))
                .when(col('warehouse_customer_name').like('Cargill%'), lit('Cargill'))
                .otherwise(col('warehouse_customer_name'))
               )

    .withColumn('frozen', f.when(col('temp_column') < 32, lit(1.)).otherwise(lit(0.)))
    .groupBy('warehouse_customer_name')
    .agg(
        f.sum('quantity').alias('quantity'),
        f.countDistinct('facility_id').alias('count_facilities'),
        f.mean('frozen').alias('frozen_pct')        
    )
    .sort(col('quantity').desc())
)
customer_totals.display()

# COMMAND ----------

biggest = ['Nestle - Finished Goods', 'General Mills, Inc.','B&G Foods, INC.','Ajinomoto Foods North America, Inc.','Leprino Foods Company','Michael Foods, Inc.']
biggest_all_frozen = [0,1,1,1,1,0]


# COMMAND ----------

cleaned_inventory.filter(col('warehouse_customer_name')=='Kroger Co.').select('facility_id').distinct().show()
