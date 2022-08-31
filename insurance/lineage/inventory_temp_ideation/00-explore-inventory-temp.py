# Databricks notebook source
# MAGIC %run "./lineage-config"

# COMMAND ----------

# MAGIC %md # Load Lineage Bronze Data
# MAGIC 
# MAGIC Due to the size of the data & dependence on spark, use ds-default cluster

# COMMAND ----------

inventory = sqlContext.sql('select * from prod_bronze.lineage_inventory').cache()
temperature = sqlContext.sql('select * from prod_bronze.lineage_device_data').cache()
facility = sqlContext.sql('select * from prod_bronze.lineage_facility').cache()

# COMMAND ----------

facility.filter(col('state')=='FL').display()

# COMMAND ----------

inv_count = ( #inventory by facility
    inventory
    .groupBy('facility_id')
    .agg(
        f.first('facility_name').alias('facility_name'),
        f.count('facility_name').alias('total_rows'),
        f.min('received_datetime').alias('earliest_received'),
        f.max('shipped_datetime').alias('latest_leave'),
        f.countDistinct('warehouse_customer_name').alias('dstnct_customers')
    )
    .sort(col('total_rows').desc())
)
#inv_count.display()

# COMMAND ----------

fac_temp = facility.select(col('id').alias('facility_id'),'name','state')
temp_count = (
    temperature
    .join(fac_temp, 'facility_id','inner')
    .groupBy('facility_id','name','state')
    .agg(
        f.countDistinct('source_id').alias('dstnct_source'),
        f.countDistinct('label').alias('dstnct_label'),
        f.count('metadata').alias('total_rows'),
        f.min('recorded_at').alias('lowest_temp_time'),
        f.max('recorded_at').alias('highest_temp_time')
    )
    .orderBy(col('total_rows').desc())
)
#temp_count.display()

# COMMAND ----------

temp_comb = temp_count.join(inv_count,'facility_id','inner').cache()
#temp_comb.display()

# COMMAND ----------

# MAGIC %md # Lineage questions
# MAGIC 
# MAGIC - Which facilities maintain temps well & when? Can we give a discount to customers using well-maintained facilities
# MAGIC - Find customers that have consistently good probe temps
# MAGIC - Are there customers that are in a facility that move through quickly & consistently
# MAGIC - can we use product # or do we need names? 
# MAGIC    - commodity to ideal temp range
# MAGIC  

# COMMAND ----------

# MAGIC %md ### Probe temp data quality

# COMMAND ----------

aggdict = {
    'row_count':[f.count,'product_code']
    ,'all_null':[f.sum,'all_null']
    ,'one_not_null':[f.sum,'at_least_one_not_null']
    ,'distinct_IB_order_number':[f.countDistinct,'inbound_purchase_order_number']
    ,'distinct_OB_order_number':[f.countDistinct,'outbound_sales_order_number']
    ,'quantity':[f.sum,'quantity']
    ,'distinct_product_description':[f.countDistinct,'product_description']
    ,'distinct_product_code':[f.countDistinct,'product_code']
}

probe_investigation = (inventory
                       .withColumn('all_null', 
                                   f.when(
                                       (col('average_temperature').isNull()) & 
                                       (col('front_temperature').isNull()) & 
                                       (col('middle_temperature').isNull()) & 
                                       (col('back_temperature').isNull()),
                                       lit(1.)
                                   ).otherwise(lit(0.))
                                  )
                       .withColumn('at_least_one_not_null', 
                                   f.when(
                                       (col('average_temperature').isNotNull()) | 
                                       (col('front_temperature').isNotNull()) | 
                                       (col('middle_temperature').isNotNull()) | 
                                       (col('back_temperature').isNotNull()),   
                                       lit(1.)
                                   ).otherwise(lit(0.))
                                  )
                       .groupBy('facility_id','facility_name','warehouse_customer_name')
                       .agg(*(v[0](v[1]).alias(k) for k,v in aggdict.items()))
                       .withColumn('all_null_pct', col('all_null') / col('row_count').cast(DoubleType()))
                       .withColumn('one_not_null_pct', col('one_not_null') / col('row_count').cast(DoubleType()))
                       .sort(col('row_count').desc())
                      )
probe_investigation.display()

# COMMAND ----------

# MAGIC %md #### Most have a significant majority of data populated, if not most

# COMMAND ----------

(
    probe_investigation
    .groupBy('facility_id')
    .agg(
        (f.sum(col('row_count')*col('one_not_null_pct'))/f.sum('row_count')).alias('avg_not_null_pct'),
        f.sum('row_count').alias('row_count')
    )
    .sort(col('row_count').desc())
).display()

# COMMAND ----------

# MAGIC %md ### Facility temperature by month

# COMMAND ----------

filter_join = (
    temp_comb
    .withColumn('time_lowbound',f.when(col('lowest_temp_time')<col('earliest_received'),col('earliest_received')).otherwise('lowest_temp_time'))
    .withColumn('time_upbound', f.when(col('highest_temp_time')>col('latest_leave'),col('latest_leave')).otherwise('highest_temp_time'))
)

#filter_join.filter(col('facility_id')=='42').show()

# COMMAND ----------

temp_month_stats = (
    temperature
    .withColumn('eom', f.last_day(col('recorded_at')))
    .withColumn('facility_device', f.concat_ws('|',col('facility_id'),col('label')))
    .groupBy('facility_device','eom')
    .agg(
        f.avg('temperature').alias('avg_temperature'),
        f.stddev('temperature').alias('std_temperature'),
        f.count('metadata').alias('row_count')
    )
    .sort(col('eom'))
)
temp_month_stats.display()

# COMMAND ----------

temp_month_stats.filter(col('facility_device')=='117|117725-0').display()

# COMMAND ----------

inventory.display()

# COMMAND ----------

try : inventory_customer_count.unpersist()
except : pass

aggdict = {
    'distinct_po':[f.countDistinct,'inbound_purchase_order_number']
    ,'distinct_so':[f.countDistinct,'outbound_sales_order_number']
    ,'quantity':[f.sum,'quantity']
    ,'avg_temp':[f.avg,'temp_column']
}
inventory_customer_count = (
    inventory
    .withColumn('all_null', 
                f.when(
                    (col('average_temperature').isNull()) & 
                    (col('front_temperature').isNull()) & 
                    (col('middle_temperature').isNull()) & 
                    (col('back_temperature').isNull()),
                    lit(1.)
                ).otherwise(lit(0.))
               )
    .withColumn('at_least_one_not_null', 
                f.when(
                    (col('average_temperature').isNotNull()) | 
                    (col('front_temperature').isNotNull()) | 
                    (col('middle_temperature').isNotNull()) | 
                    (col('back_temperature').isNotNull()),   
                    lit(1.)
                ).otherwise(lit(0.))
               )
    .withColumn('temp_column', f.coalesce('middle_temperature','front_temperature','back_temperature','average_temperature')) # AVERAGE TEMPERATURE IS 👎 this should be switched
    .filter(col('at_least_one_not_null') > 0)
    .groupBy('warehouse_customer_name','facility_id','facility_name','product_code','product_description')
    .agg(*(v[0](v[1]).alias(k) for k,v in aggdict.items()))
).cache()
inventory_customer_count.display()

# COMMAND ----------

( # biggest customers
    inventory_customer_count
    .groupBy('warehouse_customer_name')
    .agg(f.countDistinct('facility_id').alias('unique_facility'),f.countDistinct('product_code').alias('unique_product'),f.sum('quantity').alias('quantity'))
    .sort(col('quantity').desc())
).display()

# COMMAND ----------

#none in florida :(
facility.join(inv_count, facility['id'] == inv_count['facility_id'], 'inner').display()

# COMMAND ----------

df = facility.join(inv_count, facility['id'] == inv_count['facility_id'], 'inner').toPandas()
#Path(lineage_project_dir).mkdir(parents=True,exist_ok=True)
#df.to_csv(os.path.join(lineage_project_dir,'inv_location_data.csv'),index=False)

# COMMAND ----------

# for map https://www.google.com/maps/d/edit?mid=1FN_qc_9grC-_bPSViJsr78ti7_0e8O0&ll=35.79506596323475%2C-99.2995795&z=5
# Victoria's map https://www.google.com/maps/d/u/0/viewer?mid=10mfh-UqkJES8ItojS7yIAPS2fTgBauE&ll=33.04269685728641%2C-97.21331359684694&z=5
from dbenv import public_url
public_url('lineage/inv_location_data.csv')

# COMMAND ----------

# Check & make sure there were no FL facilities in the old data
path = '/FileStore/shared_uploads/pnormile@parsyl.com/lineage/shared_data'
files = files_under(path)
dfs = [spark.read.option('header','true').csv(p) for p in files]
df_all = reduce(DataFrame.unionAll, dfs)
df_all.select('facility_name').distinct().display()

# COMMAND ----------

df_all.select('facility_name').distinct().display()

# COMMAND ----------

# MAGIC %md ### Customer/product/facility aggregation

# COMMAND ----------

facility_subset = (facility
                   .select(col('id').alias('facility_id'),'latitude','longitude','commodity','city','state','name')
                  )

inventory_cust_fac = inventory_customer_count.join(facility_subset, 'facility_id', 'inner').toPandas()
inventory_cust_fac

# COMMAND ----------

inventory_cust_fac.product_description.value_counts()

# COMMAND ----------

inventory_cust_fac.commodity.value_counts()

# COMMAND ----------

bigpiv = inventory_cust_fac.pivot_table(
    index=['facility_name','warehouse_customer_name',],
    columns=['commodity'],
    values=['avg_temp'],
    aggfunc=np.mean
)

bigpiv.columns = [x[1] for x in bigpiv.columns]
bigpiv.loc['Algona',]['Poultry; Fruits & Vegetables']

# COMMAND ----------

# MAGIC %md ### Plot distribution of average by commodity type/facility
# MAGIC 
# MAGIC each point in the series is the average of average per good over a customer's experience in that facility, so not that great

# COMMAND ----------

def boxplot(commodity, ax) : 
    series = bigpiv[~bigpiv[commodity].isna()][commodity]
    n = len(series)
    series = series.reset_index()
    sns.boxplot(data=series, x='facility_name',y=commodity,ax=ax)
    medians = series.groupby(['facility_name'])[commodity].median().values
    nobs = series['facility_name'].value_counts().sort_index().values
    nobs = [str(x) for x in nobs.tolist()]
    nobs = ["n: " + i for i in nobs]
    pos = range(len(nobs))
    if len(ax.get_xticklabels()) > 1 : 
        ax.set_xticklabels(ax.get_xticklabels(), rotation = 38)
    for tick,label in zip(pos,ax.get_xticklabels()):
        ax.text(pos[tick],
                medians[tick] + 0.03,
                nobs[tick],
                horizontalalignment='center',
                size='x-small',
                color='black',
                weight='semibold')    
    #plt.show()
fig,ax = plt.subplots()
boxplot('Poultry; Fruits & Vegetables', ax)
plt.show()

# COMMAND ----------

fig, axs = plt.subplots(figsize=(24,35), ncols=3, nrows=6)
for i, x in enumerate(bigpiv.columns) : 
    row, colm = i // 3, i % 3
    boxplot(x, axs[row,colm])
plt.show()

# COMMAND ----------

try : inv_not_null.unpersist()
except : pass
inv_not_null = (
    inventory
    .withColumn('all_null', 
                f.when(
                    (col('average_temperature').isNull()) & 
                    (col('front_temperature').isNull()) & 
                    (col('middle_temperature').isNull()) & 
                    (col('back_temperature').isNull()),
                    lit(1.)
                ).otherwise(lit(0.))
               )
    .withColumn('at_least_one_not_null', 
                f.when(
                    (col('average_temperature').isNotNull()) | 
                    (col('front_temperature').isNotNull()) | 
                    (col('middle_temperature').isNotNull()) | 
                    (col('back_temperature').isNotNull()),   
                    lit(1.)
                ).otherwise(lit(0.))
               )
    .withColumn('temp_column', f.coalesce('middle_temperature','front_temperature','back_temperature','average_temperature'))
    .filter(col('at_least_one_not_null') > 0)
)

select_fields = [
    'facility_id','facility_name','product_code', 'product_description', 'warehouse_customer_name', 'quantity', 'received_datetime',
     'inbound_purchase_order_number','average_temperature', 'front_temperature', 'middle_temperature', 'back_temperature', 'shipped_datetime',
     'outbound_sales_order_number', 'all_null', 'at_least_one_not_null', 'temp_column', 'latitude', 'longitude', 'commodity', 'city',
     'state', 'name'
]
inv_not_null = inv_not_null.join(facility_subset, 'facility_id','inner').select(select_fields).cache()

# COMMAND ----------

inv_not_null.groupBy('warehouse_customer_name','commodity','facility_name').agg(f.count('product_code').alias('row_count')).sort(col('row_count').desc()).display()

# COMMAND ----------

mira_loma = inv_not_null.filter(col('facility_name')=='Mira Loma').toPandas()
mira_loma['dwell_time'] = mira_loma['shipped_datetime'] - mira_loma['received_datetime']
mira_loma['dwell_days'] = mira_loma['dwell_time'].dt.days

# COMMAND ----------

mira_loma_tubs = mira_loma[mira_loma.product_description.str.startswith('TUBS -')]
mira_loma_tubs

# COMMAND ----------

mira_loma_tubs['dwell_days'].hist(bins=50)

# COMMAND ----------

mira_loma_tubs.groupby(['product_description'])['dwell_days'].agg(['mean','std','count']).reset_index().sort_values('mean',ascending=False)

# COMMAND ----------

# MAGIC %md ## IS SOME OF THIS IN FAHRENHEIT AND CELSIUS?!
# MAGIC 
# MAGIC I believe it is all in Fahrenheit, but ice cream temps should be really cold (-20 to -15 F in transit, no more than 0 F)

# COMMAND ----------

plt.figure(figsize=(24,16))
sns.scatterplot(data=mira_loma_tubs, x='dwell_days',y='temp_column',hue='product_description')
plt.title("ice creams in mira loma")
plt.show()

# COMMAND ----------

import plotly.express as px
fig = px.scatter(mira_loma_tubs.sample(int(len(mira_loma_tubs)*0.2)), x="dwell_days", y="temp_column", color="product_description", hover_data=['product_description'],
                title='ice cream in mira loma')
fig.show()

# COMMAND ----------

mira_loma_tubs.product_code.value_counts()

# COMMAND ----------

# MAGIC %md ### Product code is most likely useless :(

# COMMAND ----------

mira_loma[['warehouse_customer_name','product_code']].drop_duplicates().groupby('product_code').count().reset_index().sort_values('warehouse_customer_name')

# COMMAND ----------

mira_loma[mira_loma['product_code']=='631200']

# COMMAND ----------

# MAGIC %md XTR3M3 OUTLIERS 🤙

# COMMAND ----------

plt.figure(figsize=(24,16))
sns.scatterplot(data=mira_loma, x='dwell_days',y='temp_column')
plt.show()

# COMMAND ----------

plt.figure(figsize=(24,16))
sns.scatterplot(data=mira_loma[mira_loma['temp_column'].between(-100,120)], x='dwell_days',y='temp_column')
plt.show()

# COMMAND ----------

wc_ml = mira_loma.warehouse_customer_name.value_counts()
top_wc_ml = [*wc_ml[wc_ml>100].index]
mira_loma_tops = mira_loma[mira_loma['warehouse_customer_name'].isin(top_wc_ml)]
def ecdf(data):
    """Compute ECDF for a one-dimensional array of measurements."""
    # Number of data points: n
    n = len(data)

    # x-data for the ECDF: x
    x = np.sort(data)

    # y-data for the ECDF: y
    y = np.arange(1, n+1) / n

    return x, y

all_x, all_y = ecdf(mira_loma_tops['dwell_days'])
wc_compare = {c:ecdf(mira_loma_tops[mira_loma_tops['warehouse_customer_name']==c]['dwell_days'])
             for c in top_wc_ml}
plt.figure(figsize=(18,10))
plt.plot(all_x,all_y)
for k,v in wc_compare.items() : 
    plt.plot(v[0], v[1], alpha=0.3)
plt.title('distribution of dwell days by customer in mira loma')    
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC 
# MAGIC # Metrics wanted
# MAGIC 
# MAGIC By customer & facility
# MAGIC - median dwell time, 80th percentile dwell time, 90th percentile dwell time
# MAGIC   - same metrics for facility overall
# MAGIC   - facility "quality" if temp readings are available
# MAGIC - incoming probe temp "quality" (volatility by product, sensibility, etc)
# MAGIC - number of types of goods
# MAGIC - percent of customers orders through facility
# MAGIC - percent of facilities orders for customer (quantity, records, etc.)

# COMMAND ----------

# MAGIC %md ## Dwell & Temperature metrics

# COMMAND ----------

try : inv_new.unpersist()
except : pass
inv_new = (inv_not_null
           .withColumn('dwell_time', f.datediff(col('shipped_datetime'),col('received_datetime')))
           .filter(col('temp_column').between(-100,100))
          ).cache()

low_orders = 50
custs_per_warehouse = 5
try : cust_fac_filter.unpersist()
except : pass

w0 = Window().partitionBy('facility_id')
# filter join
cust_fac_filter = (inv_new
                   .groupBy('warehouse_customer_name','facility_id')
                   .agg(f.count('product_code').alias('row_count'))
                   .filter(col('row_count') >= low_orders)
                   .withColumn('custs_warehouse', f.count('row_count').over(w0))
                   .filter(col('custs_warehouse') >= custs_per_warehouse)
                   .select('warehouse_customer_name','facility_id')
                  )

# has dwell stats, needs temp stats
cust_fac_0 = (inv_new
              .join(cust_fac_filter, ['warehouse_customer_name','facility_id'],'inner')
              .groupBy('warehouse_customer_name','facility_id')
              .agg(
                  f.first('facility_name').alias('facility_name'),
                  f.expr('percentile(dwell_time, 0.5)').alias('median_dwell_custfac'),
                  f.expr('percentile(dwell_time, 0.8)').alias('pctl80_dwell_custfac'),
                  f.expr('percentile(dwell_time, 0.9)').alias('pctl90_dwell_custfac'),
                  f.sum('quantity').alias('quantity_custfac'),
                  f.mean('temp_column').alias('temp_mean_custfac'),
                  f.stddev('temp_column').alias('temp_std_custfac'),
                  f.count('product_code').alias('row_count_custfac'),
                  f.countDistinct('product_code').alias('distinct_product_code_custfac'),
                  f.countDistinct('product_description').alias('distinct_product_description_custfac')
              )
             )

fac_0 = (inv_new
         .join(cust_fac_filter, ['warehouse_customer_name','facility_id'],'inner')
         .groupBy('facility_id')
         .agg(
             f.first('name').alias('name'),
             f.first('state').alias('state'),
             f.first('latitude').alias('latitude'),
             f.first('longitude').alias('longitude'),
             f.expr('percentile(dwell_time, 0.5)').alias('median_dwell_fac'),
             f.expr('percentile(dwell_time, 0.8)').alias('pctl80_dwell_fac'),
             f.expr('percentile(dwell_time, 0.9)').alias('pctl90_dwell_fac'),
             f.sum('quantity').alias('quantity_fac'),
             f.mean('temp_column').alias('temp_mean_fac'),
             f.stddev('temp_column').alias('temp_std_fac'),
             f.count('product_code').alias('row_count_fac'),
             f.countDistinct('product_code').alias('distinct_product_code_fac'),
             f.countDistinct('product_description').alias('distinct_product_description_fac'),
             f.countDistinct('warehouse_customer_name').alias('unq_customers')
         )
        )

cust_0 = (inv_new
          .join(cust_fac_filter, ['warehouse_customer_name','facility_id'],'inner')
          .groupBy('warehouse_customer_name')
          .agg(
              f.expr('percentile(dwell_time, 0.5)').alias('median_dwell_cust'),
              f.expr('percentile(dwell_time, 0.8)').alias('pctl80_dwell_cust'),
              f.expr('percentile(dwell_time, 0.9)').alias('pctl90_dwell_cust'),
              f.sum('quantity').alias('quantity_cust'),
              f.mean('temp_column').alias('temp_mean_cust'),
              f.stddev('temp_column').alias('temp_std_cust'),
              f.count('product_code').alias('row_count_cust'),
              f.countDistinct('product_code').alias('distinct_product_code_cust'),
              f.countDistinct('product_description').alias('distinct_product_description_cust'),
              f.countDistinct('facility_id').alias('cust_facilities')
          )
         )

w1 = Window().partitionBy('facility_id').orderBy('median_dwell_custfac')
w2 = Window().partitionBy('facility_id').orderBy('pctl80_dwell_custfac')
w3 = Window().partitionBy('facility_id').orderBy('pctl90_dwell_custfac')

customer_metric_table = (cust_fac_0
                         .join(cust_0, 'warehouse_customer_name', 'inner')
                         .join(fac_0, 'facility_id', 'inner')
                         .withColumn('median_rank', f.row_number().over(w1).cast(DoubleType()) / col('unq_customers'))
                         .withColumn('pctl80_rank', f.row_number().over(w2).cast(DoubleType()) / col('unq_customers'))
                         .withColumn('pctl90_rank', f.row_number().over(w3).cast(DoubleType()) / col('unq_customers'))
                         .withColumn('dwell_better_med', 
                                     f.when(col('median_dwell_custfac') < col('median_dwell_fac'), 
                                            lit(1))
                                     .otherwise(lit(0))
                                    )
                         .withColumn('dwell_better_80',
                                     f.when(col('pctl80_dwell_custfac') < col('pctl80_dwell_fac'),
                                           lit(1))
                                     .otherwise(lit(0))
                                    )
                         .withColumn('dwell_better_90',
                                     f.when(col('pctl90_dwell_custfac') < col('pctl90_dwell_fac'),
                                           lit(1))
                                     .otherwise(lit(0))
                                    )
                         .withColumn('incoming_temp_volatility_better',
                                     f.when(col('temp_std_custfac') < col('temp_std_fac'),
                                           lit(1))
                                     .otherwise(lit(0))
                                    )
                         .withColumn('incoming_temp_mean_lower',
                                     f.when(col('temp_mean_custfac') < col('temp_mean_fac'),
                                           lit(1))
                                     .otherwise(lit(0))
                                    )
                        ).toPandas()

# COMMAND ----------

def get_subset_dists(compare_custs: list, facility:int, field='dwell_time') : 
    """
    get the distribution of field by customers & compare to overall for facility
    """
    dist_all = inv_new.filter(col('facility_id')==facility).select(field).toPandas().values.ravel()
    retr = lambda x : inv_new.filter((col('facility_id')==facility) & (col('warehouse_customer_name')==x)).select(field).toPandas().values.ravel()
    out = [retr(c) for c in compare_custs]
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

compare_dists(['CSM Bakery Solutions LLC','Peak Foods, LLC'], 478)

# COMMAND ----------

compare_dists(['Harlan Bakeries LLC','Jackson Hutch Dairy','Nordic Ice'],12)

# COMMAND ----------

# MAGIC %md #### Nordic ice by temp & dwell

# COMMAND ----------

###### NORDIC ICE
facs_ni = [12,19,60,167,201,347]
for fac in facs_ni : 
    compare_dists(['Nordic Ice'], fac)

# COMMAND ----------

###### NORDIC ICE
facs_ni = [12,19,60,167,201,347]
for fac in facs_ni : 
    compare_dists(['Nordic Ice'], fac, 'temp_column')

# COMMAND ----------

# MAGIC %md #### LRD Intercompany by temp & dwell

# COMMAND ----------

###### LRD Intercompany
facs_lrd = [18,23,25,28,42,201]
for fac in facs_lrd : 
    compare_dists(['LRD Intercompany'],fac)

# COMMAND ----------

###### LRD Intercompany
facs_lrd = [18,23,25,28,42,201]
for fac in facs_lrd : 
    compare_dists(['LRD Intercompany'],fac, 'temp_column')

# COMMAND ----------

# MAGIC %md ### Customer level stats

# COMMAND ----------

customer_stats = customer_metric_table.groupby('warehouse_customer_name').agg(
    median_better_pct = pd.NamedAgg('dwell_better_med',np.mean),
    pctl80_better_pct = pd.NamedAgg('dwell_better_80', np.mean),
    pctl90_better_pct = pd.NamedAgg('dwell_better_90', np.mean),
    better_volatility = pd.NamedAgg('incoming_temp_volatility_better', np.mean),     
    lower_incoming_mean = pd.NamedAgg('incoming_temp_mean_lower', np.mean),
    customer_facilities = pd.NamedAgg('cust_facilities','first'),
    product_codes = pd.NamedAgg('distinct_product_code_cust', 'first'),
    quantity = pd.NamedAgg('quantity_custfac',np.sum),
    row_count = pd.NamedAgg('row_count_custfac',np.sum),
    median_rank = pd.NamedAgg('median_rank',np.mean),
    pctl80_rank = pd.NamedAgg('pctl80_rank',np.mean),
    pctl90_rank = pd.NamedAgg('pctl90_rank',np.mean)
).sort_values('quantity', ascending=False)
customer_stats.head(30)

# COMMAND ----------

from sklearn.preprocessing import MinMaxScaler
from sklearn.cluster import KMeans
mm = MinMaxScaler()
X = mm.fit_transform(customer_stats)
km = KMeans(5, random_state=299) 
km.fit(X)
customer_stats['label_5'] = km.labels_
customer_stats.label_5.value_counts()

# COMMAND ----------

customer_stats[customer_stats['label_5']==0].describe()

# COMMAND ----------

customer_stats[customer_stats['label_5']==1].describe()

# COMMAND ----------

customer_stats[customer_stats['label_5']==2].describe()

# COMMAND ----------

customer_stats[customer_stats['label_5']==3].describe()

# COMMAND ----------

customer_stats[customer_stats['label_5']==4].describe()

# COMMAND ----------

customer_stats[customer_stats['label_5']==1]

# COMMAND ----------

customer_metric_table[customer_metric_table['warehouse_customer_name']=='Del Real Foods'].T

# COMMAND ----------

customer_metric_table[customer_metric_table['warehouse_customer_name']=='J&J Snack Foods Corp.'].T

# COMMAND ----------

# MAGIC %md ##Goods
# MAGIC 
# MAGIC Want to find companies that ship "similar" goods based on a hierarchy
# MAGIC 
# MAGIC Examples: 
# MAGIC - Ice cream
# MAGIC - Meat 
# MAGIC   - Meat - Poultry 
# MAGIC     - Meat - Poultry - Frozen 
# MAGIC   - Meat - Beef 
# MAGIC - Finished Meals
# MAGIC 
# MAGIC etc.
# MAGIC 
# MAGIC With Hierarchy, want ideal temperature ranges to see how often goods arrive in ideal range
# MAGIC 
# MAGIC This is in the ideation stage & is continued in the next notebook. Key tables are saved so you don't have to run this script all over again.

# COMMAND ----------

get_subset_dists(['Del Real Foods'], 25, 'product_description')

# COMMAND ----------

get_subset_dists(['J&J Snack Foods Corp.'], 25, 'product_description')[0],get_subset_dists(['J&J Snack Foods Corp.'], 182, 'product_description')[0]

# COMMAND ----------

x,y = get_subset_dists(['J&J Snack Foods Corp.'], 25, 'product_description')[0], get_subset_dists(['J&J Snack Foods Corp.'], 25, 'temp_column')[0]
df = pd.concat((pd.Series(x,name='desc'),pd.Series(y,name='temp')), axis=1)
df.desc.value_counts()

# COMMAND ----------

# MAGIC %md ### Bring in hack day model (may need improvements)

# COMMAND ----------

#run_commodities = False

#if run_commodities : 
#    dbutils.notebook.run("./90-nlp-goods-classification", timeout_seconds=60*30,) # run this on single-node or single-node-large
    
goods = (spark
         .read
         .format('delta')
         .load(os.path.join('dbfs:/FileStore/projects/users/pnormile/lineage/','commodity_df'))
         .withColumnRenamed('commodity','sim_commodity')
        )

# COMMAND ----------

goods_by_cust = (inv_new
                 .join(cust_fac_filter, ['warehouse_customer_name','facility_id'],'inner')
                 .join(goods, ['warehouse_customer_name','product_description'])
                 .select(['warehouse_customer_name','product_description','sim_commodity'])
                 .dropDuplicates()
                ).toPandas()
goods_by_cust

# COMMAND ----------

goods_piv = pd.pivot_table(
    goods_by_cust,
    index='warehouse_customer_name',
    columns='sim_commodity',
    values='product_description',
    aggfunc=len,
    fill_value=0
)
cols = goods_piv.columns
goods_piv['count_items'] = goods_piv.loc[:,cols].sum(axis=1)
goods_piv['rel_vol'] = goods_piv.loc[:,cols].std(axis=1) / goods_piv['count_items']
goods_piv.sort_values('rel_vol',ascending=False) # high relative vol means one column with number and lots of zero columns, likely

# COMMAND ----------

goods_piv.loc[:,cols].sum(axis=0)

# COMMAND ----------

colname = lambda x : cols[x]
goods_piv['most_common'] = goods_piv.loc[:,cols].apply(lambda x : colname(np.argmax(x)), axis=1)

# COMMAND ----------

goods_piv.loc['J&J Snack Foods Corp.']

# COMMAND ----------

goods_by_cust[goods_by_cust['warehouse_customer_name']=='J&J Snack Foods Corp.']

# COMMAND ----------

# MAGIC %md ### Wikipedia description of warehouse customer names

# COMMAND ----------

lineage_customers = [*goods_piv.index]
resave = False 
if resave : 
    with open(os.path.join(lineage_project_dir, 'lineage_customers.pkl'), 'wb') as file : 
        pickle.dump(lineage_customers, file, protocol=pickle.HIGHEST_PROTOCOL)

# COMMAND ----------

with open(os.path.join(lineage_project_dir, 'wikipedia_customer_desc.pkl'), 'rb') as file : 
    wiki_summary = pickle.load(file)

# COMMAND ----------

wiki_summary

# COMMAND ----------

# MAGIC %md #### Focus on seafood and produce first

# COMMAND ----------

words = """Fresh Fish
Frozen Fish
Frozen Shellfish
Unpasteurized Refrigerated ROP Seafood
Pasteurized Refrigerated ROP Seafood
Frozen ROP Seafood
Live Shellfish
Shucked Fresh Shellfish"""
import nltk
nltk.download('punkt')
tokens = list(set(nltk.word_tokenize(words)))

# COMMAND ----------

for k,v in wiki_summary.items() : 
    
    if np.array([True if tok in v else False for tok in tokens]).any() : 
        newtok = list(set(nltk.word_tokenize(v)))
        foundwords = set(newtok).intersection(set(tokens))
        foundwods = [tok for tok in tokens if tok in v]
        print(k, foundwords)

# COMMAND ----------

hlfi = 'High Liner Foods Incorporated'
psg = 'Pacific Seafood Group'

goods_piv.loc[[hlfi,psg],:]

# COMMAND ----------

customer_metric_table[customer_metric_table['warehouse_customer_name']==hlfi].T

# COMMAND ----------

customer_metric_table[customer_metric_table['warehouse_customer_name']==psg].T

# COMMAND ----------

get_subset_dists(compare_custs=[hlfi],facility=60,field='product_description')[0]

# COMMAND ----------

get_subset_dists(compare_custs=[psg],facility=44,field='product_description')[0]

# COMMAND ----------

compare_dists([hlfi],60, 'temp_column')
compare_dists([hlfi],60, 'dwell_time')

# COMMAND ----------

compare_dists([psg],44, 'temp_column')
compare_dists([psg],44, 'dwell_time')

# COMMAND ----------

# MAGIC %md # Save work
# MAGIC 
# MAGIC Save most important tables to continue working on 

# COMMAND ----------

save_again = True

if save_again : 
    with open(os.path.join(lineage_project_dir, 'customer_comparison_stats.pkl'), 'wb') as file : 
        pickle.dump(customer_stats,file, protocol=pickle.HIGHEST_PROTOCOL)

    (
        inv_new
        .write
        .format('delta')
        .option('header','true')
        .mode('overwrite')
        .save(os.path.join(lineage_project_dir_spark, 'cleaned_inventory'))
    )

    (
        spark
        .createDataFrame(customer_metric_table)
        .write
        .format('delta')
        .option('header','true')
        .mode('overwrite')
        .save(os.path.join(lineage_project_dir_spark, 'customer_by_facility_metrics'))
    )

# COMMAND ----------


