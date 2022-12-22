# Databricks notebook source
# MAGIC %run "./lineage-config"

# COMMAND ----------

inventory = sql('select * from prod_bronze.lineage_inventory')
top_customers = (inventory
                 .withColumn('warehouse_customer_name',
                             f.when(col('warehouse_customer_name').like('General Mills%'), lit('General Mills, Inc.'))
                             .when(col('warehouse_customer_name').like('Nestle%'), lit('Nestle'))
                             .when(col('warehouse_customer_name').like('Lactalis American%'), lit('Lactalis American Group, Inc.'))
                             .when(col('warehouse_customer_name').like('%J&J Snack%'), lit('J&J Snack Foods Corp.'))
                             .when(col('warehouse_customer_name').like('%Cargill%'), lit('Cargill'))
                             .when(col('warehouse_customer_name').like('%Conagra%'), lit('Conagra Brands'))
                             .otherwise(col('warehouse_customer_name'))
                            )
                 .groupBy('warehouse_customer_name')
                 .agg(f.sum('quantity').alias('quantity'))
                 .sort(col('quantity').desc())
                )
top_customers.display()

# COMMAND ----------

hubspot_deal = sql("""select * from hubspot.deal where deal_pipeline_id = '4487265'""")
hubspot_deal.select('property_dealname').distinct().show()

# COMMAND ----------

top_cust_pd = top_customers.toPandas()
top_100 = top_cust_pd.head(100)
hubspot = hubspot_deal.select('deal_id','property_dealname').toPandas()

# COMMAND ----------

from functools import lru_cache
def lev_dist(a, b):
    '''
    This function will calculate the levenshtein distance between two input
    strings a and b
    
    params:
        a (String) : The first string you want to compare
        b (String) : The second string you want to compare
        
    returns:
        This function will return the distnace between string a and b.
        
    example:
        a = 'stamp'
        b = 'stomp'
        lev_dist(a,b)
        >> 1.0
    '''
    
    @lru_cache(None)  # for memorization
    def min_dist(s1, s2):

        if s1 == len(a) or s2 == len(b):
            return len(a) - s1 + len(b) - s2

        # no change required
        if a[s1] == b[s2]:
            return min_dist(s1 + 1, s2 + 1)

        return 1 + min(
            min_dist(s1, s2 + 1),      # insert character
            min_dist(s1 + 1, s2),      # delete character
            min_dist(s1 + 1, s2 + 1),  # replace character
        )

    return min_dist(0, 0)


# COMMAND ----------

def closest_name(name, compare=hubspot['property_dealname']) :
    df = pd.concat([compare, compare.apply(lambda x : lev_dist(x, name))], axis=1)
    df.columns = ['name','distance']
    df.sort_values('distance',inplace=True)
    return list(df['name'].iloc[0:3])
closest_name('General Mills, Inc.')

# COMMAND ----------

top_100['closest_name'] = top_100['warehouse_customer_name'].apply(lambda x : closest_name(x,))
top_100
