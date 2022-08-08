# Databricks notebook source
# MAGIC %run "./lineage-config"

# COMMAND ----------

# MAGIC %md # Prep tables based on previous workbook

# COMMAND ----------

customers = ['General Mills, Inc.','Nestle','B&G Foods, INC.', 'Cargill','Hormel Foods Corporation','Conagra Brands','Kroger Co.',"Albertson's Companies, Inc",
            'Jasper Wyman & Son']

cleaned_inventory = ( # this table has records with at least one temp reading and excludes readings outside (-100,100)
    spark
    .read
    .format('delta')
    .option('header','true')
    .load(os.path.join(lineage_project_dir_spark, 'cleaned_inventory'))
)
cleaned_inventory = (cleaned_inventory # some of the customers have multiple names or split by fresh/frozen
                     .withColumn('warehouse_customer_name',
                       f.when(col('warehouse_customer_name').like('General Mills%'), lit('General Mills, Inc.'))
                       .when(col('warehouse_customer_name').like('Nestle%'), lit('Nestle'))
                       .when(col('warehouse_customer_name').like('Lactalis American%'), lit('Lactalis American Group, Inc.'))
                       .when(col('warehouse_customer_name').like('%J&J Snack%'), lit('J&J Snack Foods Corp.'))
                       .when(col('warehouse_customer_name').like('%Cargill%'), lit('Cargill'))
                       .when(col('warehouse_customer_name').like('%Conagra%'), lit('Conagra Brands'))
                       .otherwise(col('warehouse_customer_name'))
                     )
                     .withColumn('focus_customer', f.when(col('warehouse_customer_name').isin(customers), col('warehouse_customer_name'))
                                 .otherwise(lit('other'))
                                )
                    )

facilities = (cleaned_inventory
              .filter(col('focus_customer') != lit('other'))
              .select('facility_id','state','name')
              .dropDuplicates(['facility_id'])
              .toPandas()
             )
facilities_list = [*facilities.facility_id.astype(str).values]
facilities_dict = facilities.set_index('facility_id').to_dict()['name']

gm = 'General Mills, Inc.'
nstl = 'Nestle'
bng = customers[2]
cg = customers[3]
hf = customers[4]
ca = customers[5]
kg = customers[6]
absn = customers[7]
jws = customers[8]

facilities = (cleaned_inventory
              .filter(col('focus_customer') != lit('other'))
              .select('facility_id','state','name')
              .dropDuplicates(['facility_id'])
              .toPandas()
             )
facilities_list = [*facilities.facility_id.astype(str).values]
facilities_dict = facilities.set_index('facility_id').to_dict()['name']
inventory = (cleaned_inventory
             .filter(col('facility_id').isin(facilities_list))
            )


facility_inbound_metrics = (inventory
                            .groupBy('facility_id','name','state')
                            .agg(
                                f.mean('front_temperature').alias('avg_front_temp'),
                                f.mean('middle_temperature').alias('avg_middle_temp'),
                                f.mean('back_temperature').alias('avg_back_temp'),
                                f.expr('percentile(front_temperature, 0.5)').alias('med_front_temp'),
                                f.expr('percentile(middle_temperature, 0.5)').alias('med_middle_temp'),
                                f.expr('percentile(back_temperature, 0.5)').alias('med_back_temp'),
                                f.sum('quantity').alias('quantity'),
                                f.count('product_description').alias('row_count')
                            )
                            .withColumn('facility_storage_class',
                                        f.when(col('med_middle_temp') < lit(0), lit('ultra cold'))
                                        .when(col('med_middle_temp') < lit(32), lit('frozen'))
                                        .when(col('med_middle_temp') < lit(40), lit('fresh'))
                                        .when(col('med_middle_temp') >= lit(40), lit('not refrigerated'))
                                        .otherwise(lit('unknown'))
                                       )
                            .sort(col('quantity').desc())
                           )

cust_goods_metrics = (inventory
                                .groupBy('warehouse_customer_name','product_description')
                                .agg(
                                    f.mean('front_temperature').alias('avg_front_temp'),
                                    f.mean('middle_temperature').alias('avg_middle_temp'),
                                    f.mean('back_temperature').alias('avg_back_temp'),
                                    f.expr('percentile(front_temperature, 0.5)').alias('med_front_temp'),
                                    f.expr('percentile(middle_temperature, 0.5)').alias('med_middle_temp'),
                                    f.expr('percentile(back_temperature, 0.5)').alias('med_back_temp'),
                                    f.sum('quantity').alias('quantity'),
                                    f.count('product_description').alias('row_count')
                                )
                                .withColumn('facility_storage_class',
                                            f.when(col('med_middle_temp') < lit(0), lit('ultra cold'))
                                            .when(col('med_middle_temp') < lit(32), lit('frozen'))
                                            .when(col('med_middle_temp') < lit(40), lit('fresh'))
                                            .when(col('med_middle_temp') >= lit(40), lit('not refrigerated'))
                                            .otherwise(lit('unknown'))
                                           )
                                .sort(col('warehouse_customer_name'),col('quantity').desc())
                               )
cust_goods_pd = cust_goods_metrics.toPandas()

cg_metrics_all = (cleaned_inventory
                    .groupBy('warehouse_customer_name','product_description')
                    .agg(
                        f.mean('front_temperature').alias('avg_front_temp'),
                        f.mean('middle_temperature').alias('avg_middle_temp'),
                        f.mean('back_temperature').alias('avg_back_temp'),
                        f.expr('percentile(front_temperature, 0.5)').alias('med_front_temp'),
                        f.expr('percentile(middle_temperature, 0.5)').alias('med_middle_temp'),
                        f.expr('percentile(back_temperature, 0.5)').alias('med_back_temp'),
                        f.sum('quantity').alias('quantity'),
                        f.count('product_description').alias('row_count')
                    )
                    .withColumn('facility_storage_class',
                                f.when(col('med_middle_temp') < lit(0), lit('ultra cold'))
                                .when(col('med_middle_temp') < lit(32), lit('frozen'))
                                .when(col('med_middle_temp') < lit(40), lit('fresh'))
                                .when(col('med_middle_temp') >= lit(40), lit('not refrigerated'))
                                .otherwise(lit('unknown'))
                               )
                    .sort(col('warehouse_customer_name'),col('quantity').desc())
                   )

lcm_hurricane = [47, 201, 46, 363, ] #13, 26 mcallen
lcm_states =  ['AK','CA','HI','OR','WA','MS','AR','MO','TN','KY','IN','IL']

cust_goods_merge = cust_goods_metrics.select('product_description','warehouse_customer_name','facility_storage_class')
cg_all_merge = cg_metrics_all.select('product_description','warehouse_customer_name','facility_storage_class')
inventory_bucket = (inventory
                    .join(cust_goods_merge, ['product_description','warehouse_customer_name'], 'inner')
                    .withColumn('cat_zone',
                                f.when((col('facility_id').isin(lcm_hurricane)) | (col('state').isin(lcm_states)), lit(1))
                                .otherwise(lit(0))
                               )
                    .withColumn('dwell_more_than_14_days', f.when(col('dwell_time') > lit(14), lit(1.)).otherwise(lit(0.)))
                    .withColumn('dwell_more_than_30_days', f.when(col('dwell_time') > lit(30), lit(1.)).otherwise(lit(0.)))
                    .withColumn('dwell_more_than_60_days', f.when(col('dwell_time') > lit(60), lit(1.)).otherwise(lit(0.)))
                    .withColumn('dwell_more_than_90_days', f.when(col('dwell_time') > lit(90), lit(1.)).otherwise(lit(0.)))
                   )

inventory_bucket_all = (cleaned_inventory
                        .join(cg_all_merge, ['product_description','warehouse_customer_name'],'inner')
                        .withColumn('cat_zone',
                                    f.when((col('facility_id').isin(lcm_hurricane)) | (col('state').isin(lcm_states)), lit(1))
                                    .otherwise(lit(0))
                                   )
                        .withColumn('dwell_more_than_14_days', f.when(col('dwell_time') > lit(14), lit(1.)).otherwise(lit(0.)))
                        .withColumn('dwell_more_than_30_days', f.when(col('dwell_time') > lit(30), lit(1.)).otherwise(lit(0.)))
                        .withColumn('dwell_more_than_60_days', f.when(col('dwell_time') > lit(60), lit(1.)).otherwise(lit(0.)))
                        .withColumn('dwell_more_than_90_days', f.when(col('dwell_time') > lit(90), lit(1.)).otherwise(lit(0.)))
                       )

customer_stats = (inventory_bucket
                  .groupBy('focus_customer','cat_zone','facility_storage_class')
                  .agg(
                      f.expr('percentile(dwell_time, 0.5)').alias('median_dwell_time'),
                      f.expr('percentile(dwell_time, 0.9)').alias('pctl90_dwell_time'),
                      f.mean('dwell_time').alias('avg_dwell_time'),
                      f.expr('percentile(front_temperature, 0.5)').alias('median_front_temperature'),
                      f.expr('percentile(middle_temperature, 0.5)').alias('median_middle_temperature'),
                      f.expr('percentile(back_temperature, 0.5)').alias('median_back_temperature'),
                      f.sum('quantity').alias('quantity'),
                      f.count('product_code').alias('row_count'),
                      (f.sum(col('dwell_more_than_14_days') * col('quantity')) / f.sum('quantity'))
                      .alias('quantity_more_than_14_days'),
                      (f.sum(col('dwell_more_than_30_days') * col('quantity')) / f.sum('quantity'))
                      .alias('quantity_more_than_30_days'),
                      (f.sum(col('dwell_more_than_60_days') * col('quantity')) / f.sum('quantity'))
                      .alias('quantity_more_than_60_days'),
                      (f.sum(col('dwell_more_than_90_days') * col('quantity')) / f.sum('quantity'))
                      .alias('quantity_more_than_90_days')
                  )
                 )
customer_stats_pd = customer_stats.toPandas().set_index(['focus_customer','cat_zone','facility_storage_class'])
customer_stats_pd = customer_stats_pd.sort_index()
def get_customer_stats(customer) : 
    """
    get all statistics from previously made table & compare to other
    """
    return customer_stats_pd.loc[[customer,'other']].T

# COMMAND ----------

# MAGIC %md # Display Stats

# COMMAND ----------

# Stats for difference in median

from scipy.stats import kruskal, mannwhitneyu
from itertools import product

buckets = ['fresh','frozen','not refrigerated','ultra cold','unknown']
compare_h_stats = ['dwell_time','back_temperature','middle_temperature','front_temperature']

def get_arrays(customer, bucket, cat, statistic) : 
    """
    get arrays for customer & other in same bucket
    to be compared on kruskal H test
    """
    
    arrays_table = (inventory_bucket
                    .filter(col('focus_customer').isin([customer,'other']))
                    .filter(col('facility_storage_class')==bucket)
                    .filter(col('cat_zone')==cat)
                    .select('focus_customer',statistic)
                   )
    array_cust = arrays_table.filter(col('focus_customer')==customer).select(statistic).toPandas()[statistic].values
    array_other = arrays_table.filter(col('focus_customer')=='other').select(statistic).toPandas()[statistic].values
    return array_cust, array_other
def get_stat(customer, bucket, cat, statistic) : 
    array_cust, array_other = get_arrays(customer, bucket, cat, statistic) 
    H,p = kruskal(array_cust, array_other)
    return H,p

try : collected_arrays.unpersist()
except : pass
collected_arrays = (inventory_bucket
                    .groupBy('focus_customer','facility_storage_class','cat_zone')
                    .agg(
                        f.collect_list('dwell_time').alias('dwell_time'),
                        f.collect_list('front_temperature').alias('front_temperature'),
                        f.collect_list('middle_temperature').alias('middle_temperature'),
                        f.collect_list('back_temperature').alias('back_temperature')
                    )
                   ).cache()

def get_stat_from_agg(customer, bucket, cat, statistic) : 
    x = (collected_arrays
         .filter((col('focus_customer').isin([customer,'other'])) & 
                 (col('facility_storage_class')==bucket) & 
                 (col('cat_zone')==cat))
         .select(statistic)
         .collect()
        )
    assert len(x)==2
    x_0, x_1 = x[0][statistic], x[1][statistic]
    H,p0 = kruskal(x_0, x_1)
    U,p1 = mannwhitneyu(x_0, x_1)
    return H,p0,U,p1

  
stats_again = False 
if stats_again : 
    stat_dict = {}
    # this would be so much faster if you could parallelize it w/ spark
    # alternatively, you could try to bring all 8M rows to pandas & filter in pandas & loop through
    for cust, bucket, cat, stat in product(customers, buckets, [0,1], compare_h_stats) : 
        key = (cust, bucket, cat, stat) 
        try : 
            H, p0, U, p1 = get_stat_from_agg(*key)
            stat_dict[key] = [H, p0, U, p1]
        except AssertionError : 
            pass
        except ValueError : 
            pass
    with open(os.path.join(lineage_project_dir,'stats_dict.pkl'), 'wb') as file : 
        pickle.dump(stat_dict, file, protocol=pickle.HIGHEST_PROTOCOL)
else : 
    with open(os.path.join(lineage_project_dir,'stats_dict.pkl'), 'rb') as file : 
        stat_dict = pickle.load(file)

# COMMAND ----------

class CustomerReport() : 
    def __init__(self, customer) : 
        assert customer in customers, f"{customer} is not one of the valid customers"
        self.customer = customer
        self.stats = get_customer_stats(self.customer)
        
    def _get_temp_dist_all(self, field = 'quantity') : 
        return self.stats.loc[field,self.customer].sort_values(ascending=False)
    
    def get_temp_dist_cat(self, idx=None) :
        assert idx in [0,1, None]
        start = self._get_temp_dist_all('quantity')
        total = start.sum()
        if idx is not None : 
            start = start.loc[idx,:]
            prop = round((start.sum() / total)*100,1)
            if idx == 1 : 
                self.name = f"Cat Zones ({repr(prop)}% of total)" 
            else : 
                self.name = f"Non-Cat Zones ({repr(prop)}% of total)"
            
        else : 
            self.name= 'Cat & Non-Cat Zones'
        self.distribution = (start/start.sum())
        
    def show_temp_dist_cat(self, idx=None) : 
        self.get_temp_dist_cat(idx)
        print(f"{self.customer} Quantity Distribution by {self.name}", "\n")
        print((self.distribution).apply(lambda x : f"{round(x*100,1)} %"))
        print("="*80)
    
    def get_compare_stats(self,stat,cat,fresh) : 
        assert stat in self.stats.index
        assert cat in [0,1, None]
        assert fresh in ['fresh','frozen','not refrigerated','ultra cold','unknown']
        stat_cust = self.stats.loc[stat].loc[self.customer].loc[cat].loc[fresh]
        stat_other = self.stats.loc[stat].loc['other'].loc[cat].loc[fresh]
        return stat_cust, stat_other
    
    def show_compare_stats_top(self, stat, top=3) : 
        stats_cust, stats_other, cats, freshs, hstat, p0, ustat, p1 = [],[],[],[],[],[],[],[]
        for i in range(top) : 
            cat, fresh = self.distribution.index[i]
            cats.append(cat)
            freshs.append(fresh)
            stat_cust, stat_other = self.get_compare_stats(stat,cat,fresh)
            stats_cust.append(stat_cust)
            stats_other.append(stat_other)
            try : 
                statistic = stat_dict[(self.customer,fresh,cat,stat[7:])]
            except : 
                statistic = [np.nan]*4
            hstat.append(statistic[0])
            p0.append(statistic[1])
            ustat.append(statistic[2])
            p1.append(statistic[3])
        data = {'statistic':[stat]*top,
                'customer':[self.customer]*top,
                'is_cat':cats,
                'temp_bucket':freshs,
                'customer_stat':stats_cust,
                'other_stat':stats_other,
                'quantity_cust':self.distribution.head(top).values,
                'H_stat':hstat,
                'p_value_h':p0,
                'U_stat':ustat,
                'p_value_u':p1
               }
        
        return pd.DataFrame(data)
    def show_mult_compare_stats_top(self, stats=['median_dwell_time',
                                                 'median_middle_temperature',
                                                 'median_front_temperature',
                                                 'median_back_temperature'], 
                                    top=3) : 
        dfs = []
        for s in stats : 
            dfs.append(self.show_compare_stats_top(s, top))
        return pd.concat(dfs, axis=0)
default_stats = ['median_dwell_time','median_middle_temperature','median_front_temperature','median_back_temperature']
interested_stats = default_stats + ['quantity_more_than_60_days'] 

# COMMAND ----------

# MAGIC %md # General Mills
# MAGIC 
# MAGIC All in CAT zone, but faster dwells, often colder probe temps
# MAGIC 
# MAGIC Rating : 👍

# COMMAND ----------

w = Window().partitionBy('warehouse_customer_name')
(inventory_bucket
 .filter(col('warehouse_customer_name')==gm)
 .withColumn('total_quantity',f.sum('quantity').over(w))
 .groupBy('facility_id','name','state')
 .agg(
     f.sum('quantity').alias('quantity'),
     f.first('total_quantity').alias('total_quantity'),
     f.expr('percentile(dwell_time, 0.5) AS median_dwell')
 )
 .withColumn('pct_quantity', col('quantity')/col('total_quantity'))
).display()

# COMMAND ----------

inventory_bucket.filter(col('warehouse_customer_name')==gm).groupBy('facility_name').agg(f.sum('quantity')).show()

# COMMAND ----------

x0 = CustomerReport(gm)
x0.show_temp_dist_cat()
x0.show_mult_compare_stats_top(stats=interested_stats).display()

# COMMAND ----------

# MAGIC %md # Nestle
# MAGIC 
# MAGIC A lot of fresh, fresh in CAT moves quicker
# MAGIC 
# MAGIC Rating : 👍

# COMMAND ----------

x1 = CustomerReport(nstl)
x1.show_temp_dist_cat()
x1.show_mult_compare_stats_top(stats=interested_stats).display()

# COMMAND ----------

# MAGIC %md # B&G Foods
# MAGIC 
# MAGIC Mostly in CAT zone, stays longer too :(
# MAGIC 
# MAGIC Rating : 👎

# COMMAND ----------

x2 = CustomerReport(bng)
x2.show_temp_dist_cat()
x2.show_mult_compare_stats_top(stats=interested_stats,top=2).display()

# COMMAND ----------

# MAGIC %md # Cargill
# MAGIC 
# MAGIC Temp bucket mostly unavailable. Moves goods very quickly in/out of CAT zone
# MAGIC 
# MAGIC Rating : 🤜 (unsure due to data limitation)

# COMMAND ----------

x3 = CustomerReport(cg)
x3.show_temp_dist_cat()
x3.show_mult_compare_stats_top(stats=interested_stats).display()

# COMMAND ----------

# MAGIC %md #Hormel Foods
# MAGIC 
# MAGIC Similar to "Other" cohort, longer dwell times for ultra cold CAT. Slightly higher frozen temps, more out by 60 days though
# MAGIC 
# MAGIC Rating : 🤜 to 👎

# COMMAND ----------

x4 = CustomerReport(hf)
x4.show_temp_dist_cat()
x4.show_mult_compare_stats_top(stats=interested_stats).display()

# COMMAND ----------

# MAGIC %md #Conagra
# MAGIC 
# MAGIC Fresh & ultra cold goods stay in cat facilities longer. A lot more stuff more than 60 days ultra frozen in CAT
# MAGIC 
# MAGIC Rating : 👎

# COMMAND ----------

x5 = CustomerReport(ca)
x5.show_temp_dist_cat()
x5.show_mult_compare_stats_top(stats=interested_stats,top=4).display()

# COMMAND ----------

# MAGIC %md # Kroger
# MAGIC 
# MAGIC Don't have a lot of facility data on this one
# MAGIC 
# MAGIC Rating : 🤜

# COMMAND ----------

x6 = CustomerReport(kg)
x6.show_temp_dist_cat()
x6.show_mult_compare_stats_top(stats=interested_stats,top=2).display()

# COMMAND ----------

# MAGIC %md # Albertson's
# MAGIC 
# MAGIC Most of their goods are fresh & in CAT zone, they move quick, but only have one facility
# MAGIC 
# MAGIC Rating : 🤜 to 👍

# COMMAND ----------

x7 = CustomerReport(absn)
x7.show_temp_dist_cat()
x7.show_mult_compare_stats_top(stats=interested_stats,top=2).display()

# COMMAND ----------

# MAGIC %md #Jasper Wyman & Son
# MAGIC 
# MAGIC Mostly non-cat. Non-cat frozen stays longer. Smaller portion ultra frozen moves through CAT faster & non-cat slower. Unknown temps.
# MAGIC 
# MAGIC Rating : 🤜

# COMMAND ----------

inventory_bucket.filter(col('warehouse_customer_name')==jws).display()

# COMMAND ----------

w = Window().partitionBy('warehouse_customer_name')
(inventory_bucket
 .filter(col('warehouse_customer_name')==jws)
 .withColumn('total_quantity',f.sum('quantity').over(w))
 .groupBy('cat_zone')
 .agg(
     f.sum('quantity').alias('quantity'),
     f.first('total_quantity').alias('total_quantity'),
     f.expr('percentile(dwell_time, 0.5) AS median_dwell')
 )
 .withColumn('pct_quantity', col('quantity')/col('total_quantity'))
).display()

# COMMAND ----------

x8 = CustomerReport(jws)
x8.show_temp_dist_cat()
x8.show_mult_compare_stats_top(stats=interested_stats,top=4).display()

# COMMAND ----------

inventory_bucket.filter(col('warehouse_customer_name')==jws).select('cat_zone','facility_name').distinct().show()

# COMMAND ----------

# MAGIC %md #Specialty Companies
# MAGIC 
# MAGIC Companies that largely carry one type of good

# COMMAND ----------

specialty_customers = ['Boardman Foods, Inc.',jws,'Pier-C Produce Inc','Pacific Tomato Growers Ltd']

# COMMAND ----------

growers = ['Boardman Foods, Inc.',jws,'Pier-C Produce Inc','Pacific Tomato Growers Ltd','Calavo Growers, Inc.']

# COMMAND ----------

# MAGIC %md # Company profile for growers

# COMMAND ----------

when_sum = lambda column, condition, aggcol : f.sum(f.when(col(column)==lit(condition),col(aggcol)).otherwise(lit(0)))
pct_total_when_sum = lambda column, condition, aggcol : when_sum(column, condition, aggcol) / f.sum(aggcol)
when_median = lambda column, condition, aggcol : f.expr(f"percentile(CASE WHEN {column} = '{condition}' THEN {aggcol} ELSE NULL END, 0.50)")
dwell_quantity = lambda field : f.sum(col(field) * col('quantity')) / f.sum('quantity')

aggdict = { # to-do collect common n-grams in description somehow
    'count_products':[f.countDistinct,'product_description'],
    'ultra_cold_quantity':[lambda x : pct_total_when_sum('facility_storage_class','ultra cold',x),'quantity'],
    'frozen_quantity':[lambda x : pct_total_when_sum('facility_storage_class','frozen',x),'quantity'],
    'fresh_quantity':[lambda x : pct_total_when_sum('facility_storage_class','fresh',x),'quantity'],
    'not_refrigerated_quantity':[lambda x : pct_total_when_sum('facility_storage_class','not refrigerated',x),'quantity'],
    'unknown_quantity':[lambda x : pct_total_when_sum('facility_storage_class','unknown',x),'quantity'],
    'quantity' : [f.sum, 'quantity'],
    'facility_count' : [f.countDistinct,'facility_id'],
    'quantity_cat':[lambda x : pct_total_when_sum('cat_zone', 1, x),'quantity'],
    'quantity_notcat':[lambda x : pct_total_when_sum('cat_zone',0,x),'quantity'],
    'median_dwell_ultra_cold':[lambda x : when_median('facility_storage_class','ultra cold',x),'dwell_time'],
    'median_dwell_frozen':[lambda x : when_median('facility_storage_class','frozen',x),'dwell_time'],
    'median_dwell_fresh':[lambda x : when_median('facility_storage_class','fresh',x),'dwell_time'],
    'median_dwell_not_refrigerated':[lambda x : when_median('facility_storage_class','not refrigerated',x),'dwell_time'],
    'median_dwell_unknown':[lambda x : when_median('facility_storage_class','unknown',x),'dwell_time'],
    'quantity_dwell_14plus_days':[dwell_quantity,'dwell_more_than_14_days'],
    'quantity_dwell_30plus_days':[dwell_quantity,'dwell_more_than_30_days'],
    'quantity_dwell_60plus_days':[dwell_quantity,'dwell_more_than_60_days'],
    'quantity_dwell_90plus_days':[dwell_quantity,'dwell_more_than_90_days']
}

def profile(company_list, name, aggdict=aggdict) : 
    """
    collect some high level stats on a group of companies
    """
    df = (inventory_bucket_all
          .filter(col('warehouse_customer_name').isin(company_list))
          .withColumn('customer_type',lit(name))
          .groupBy('warehouse_customer_name','customer_type')
          .agg(*(v[0](v[1]).alias(k) for k,v in aggdict.items()))
         )
    return df

profile(growers, 'growers',aggdict).display()

# COMMAND ----------

#Pier-C Produce Inc or Pacific Tomato Growers Ltd or Boardman Foods, Inc. plot probe temps over time - are they stable for given goods? 

# COMMAND ----------

inventory_bucket_all.filter(col('warehouse_customer_name')=='Pier-C Produce Inc').select('product_description').distinct().collect()
pier_c = (inventory_bucket_all
          .filter(col('warehouse_customer_name')=='Pier-C Produce Inc')
          .withColumn('product_description_mod',
                      f.expr(
                          """
                          CASE WHEN product_description LIKE '%CAR%' OR product_description LIKE '%CELLO%'
                              THEN 'CARROTS'
                          WHEN product_description LIKE '%ONION%' 
                              THEN 'ONIONS'
                          WHEN product_description LIKE '%BLUEBER%'
                              THEN 'BLUEBERRIES'
                          ELSE 'UNKNOWN'
                          END
                          """
                      )
                     )
          .withColumn('month_received', f.last_day('received_datetime'))
          .select('product_description_mod','month_received','average_temperature','front_temperature','middle_temperature','back_temperature')
          .toPandas()
         )

def boxplot_goods(data, field, goods=None,title=None) : 
    """
    make a time box plot of the goods type
    need to create a product_description_mod field beforehand
    """
    
    fig,ax = plt.subplots(figsize=(12,8))
    if goods is not None : 
        assert type(goods) == list
        data = data[data['product_description_mod'].isin(goods)]
    data[field]
    sns.boxplot(data=data,x='month_received',y=field,hue='product_description_mod',ax=ax)
    mn,mx = ax.get_xbound()
    #ax.hlines(0,mn,mx)
    ax.hlines(32,mn,mx)
    for i,tick in enumerate(ax.get_xticklabels()):
        #tick.set_rotation(45+ np.random.randint(-35,35,size=1)[0])
        #tick.set_rotation(45*(i/13)*2)
        tick.set_rotation(45)
    if title is not None : 
        plt.title(title)
    plt.show()
    
boxplot_goods(pier_c, 'back_temperature',['CARROTS'])

# COMMAND ----------

jws_data = (inventory_bucket_all
          .filter(col('warehouse_customer_name')=='Jasper Wyman & Son')
          .withColumn('product_description_mod',
                      f.expr(
                          """
                          CASE WHEN (product_description LIKE '%BLUE%' OR product_description LIKE '%BERR%')
                              THEN 'BLUEBERRY'
                          WHEN product_description LIKE '%RASP%' 
                              THEN 'RASPBERRY'
                          WHEN product_description LIKE '%STRAW%'
                              THEN 'STRAWBERRY'
                          WHEN product_description LIKE '%MANGO%'
                              THEN 'MANGO'
                          WHEN product_description LIKE '%BLACK%'
                              THEN 'BLACKBERRY'
                          WHEN product_description LIKE '%COCONUT%'
                              THEN 'COCONUT'
                          WHEN (product_description LIKE '%CHER%' or product_description LIKE '%TART CH%')
                              THEN 'CHERRY'
                          WHEN product_description like '%PINEAPPLE%'
                              THEN 'PINEAPPLE'
                          WHEN product_description like '%BANANA%' 
                              THEN 'BANANA'
                          WHEN product_description like '%PEACH%'
                              THEN 'PEACH'
                          WHEN product_description LIKE '%KALE%' 
                              THEN 'KALE'
                          ELSE 'UNKNOWN'
                          END
                          """
                      )
                     )
          .withColumn('month_received', f.last_day('received_datetime'))
          .select('product_description_mod','month_received','average_temperature','front_temperature','middle_temperature','back_temperature',
                 'quantity')
          .toPandas()
            .sort_values('month_received')
         )
x=jws_data.groupby('product_description_mod')['quantity'].agg('sum').reset_index().sort_values('quantity',ascending=False)
x

# COMMAND ----------

boxplot_goods(jws_data, 'middle_temperature',['BLUEBERRY','CHERRY'], jws)

# COMMAND ----------

inventory_bucket_all.filter(col('warehouse_customer_name')=='Jasper Wyman & Son').groupBy('product_description').count().sort(col('count').desc()).display()
'BLUE','STRW','RASP','BERRY','BERRIES','STRAW','CH','MANGO','BLACK','BANANA','PINEAPPLE','COCONUT','KALE','CHE','CHERRIES','CHERRIE'

# COMMAND ----------

# MAGIC %md #Company profile for ice cream

# COMMAND ----------

ice_cream = ['Alta-Dena Certified Dairy, LLC.','Ehrlers Ice Cream','The Mochi Ice Cream Company','High Road Craft Ice Cream, Inc.',
            "Jeni's Splendid Ice Creams, LLC",'Dolcezza Gelato']
display(profile(ice_cream,'ice cream',aggdict))

# COMMAND ----------

# MAGIC %md #Company profile for Seafood

# COMMAND ----------

seafood_companies = ['Slade Gorton & Co.','Pacific Seafood Group', 'Westward Seafoods, Inc.',
       'Alyeska Seafoods, Inc.','Sleeping Giant Inc.','Coastal Villages Seafoods LLC','High Liner Foods Incorporated',
        'Chang International (Qingdao)','F. W. Bryce, Inc.','Seatech Corporation','Panapesca USA Corp.',
         'Northern Seafood Sales','Uwajimaya, RCS Seafood','Wild For Salmon','Chesapeake Bay Packing, LLC',
          'Pacific Sustainable Seafood','Orca Bay Foods, LLC','E&E Foods Corporation','Pike Place Fish Market Inc',
           'Da Yang Seafood','Leader Creek Fisheries, L.L.C.','Trident Seafoods Corporation',
            'Southwind Foods / Great American Seafood Imports','South Bend Products','Great Western Pacific, Inc.',
             'Silver Bay Seafoods, L.L.C.','American Seafoods Group LLC','Arctic Seafoods',
                     'Bornstein Astoria Pacific Seafoods, Inc.','Bumble Bee Seafoods, L.P.',
                         'Ocean Seafoods Co.']
profile(seafood_companies,'seafood',aggdict).display()

# COMMAND ----------

#### this might help you get to collecting top n-grams from descriptions
data = [
 ("James,,Smith",["Java","Scala","C++","C++","Scala","Scala","Scala"],["Spark","Java"],"OH","CA"),
 ("Michael,Rose,",["Spark","Java","C++","Java"],["Spark","Java"],"NY","NJ"),
 ("Robert,,Williams",["CSharp","VB","VB","VB"],["Spark","Python"],"UT","NV")
]

from pyspark.sql.types import StringType, ArrayType,StructType,StructField
schema = StructType([ 
    StructField("name",StringType(),True), 
    StructField("languagesAtSchool",ArrayType(StringType()),True), 
    StructField("languagesAtWork",ArrayType(StringType()),True), 
    StructField("currentState", StringType(), True), 
    StructField("previousState", StringType(), True)
  ])

df = spark.createDataFrame(data=data,schema=schema)
(df
 .withColumn('exp',f.explode('languagesAtSchool'))
 .groupBy('name','exp')
 .agg(f.count('currentState').alias('count'))
 .withColumn('maptype',f.create_map(col('exp'),col('count')))
 .groupBy('name')
 #.agg(f.create_map(col('exp'),col('count')).alias('maptype'))
 #
 .agg((f.collect_list('maptype')))
).display()

# COMMAND ----------

# MAGIC %md # Company profile for dairy

# COMMAND ----------

dairy_companies = ['Aurora Dairy Frozen','Aurora Organic Dairy','DFA Dairy Brands LLC, Rockford',
 'Darigold-Milk','Heritage Farms Dairy','Jackson Hutch Dairy','Saputo Dairy Foods Usa, LLC',
 'Scott Bros. Dairy, Inc.','Sommer Maid Creamery Inc','The Icelandic Milk and Skyr Corporation',
 'Turkey Hill Dairy']
profile(dairy_companies, 'dairy',aggdict).display()
