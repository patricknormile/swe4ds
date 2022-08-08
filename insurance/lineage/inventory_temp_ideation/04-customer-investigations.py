# Databricks notebook source
# MAGIC %run "./lineage-config"

# COMMAND ----------

# MAGIC %md #Customer level investigation
# MAGIC 
# MAGIC ###Customers to focus on will be : 
# MAGIC - General Mills, Inc. (top 3)
# MAGIC - Nestle (top 3)
# MAGIC - B&G Foods, INC. (top 3)
# MAGIC - Cargill (fresh & frozen, variety locations, relationship)
# MAGIC - Hormel Foods Corporation (fresh & frozen, variety locations)
# MAGIC - Conagra Brands (fresh & frozen, variety locations)
# MAGIC - Kroger Co. (fresh & frozen, 2 locations, grocery)
# MAGIC - Albertson's Companies, Inc (fresh & frozen, 1 location, grocery)
# MAGIC - Jasper Wyman & Son (high volume, currently quoting)

# COMMAND ----------

# MAGIC %md # Workbook components
# MAGIC 
# MAGIC There are two overarching sections to this notebook. First, I try to compare a customer in each warehouse to every other customer in that warehouse. This is not ideal, because I could be comparing a customer's fresh goods to some other customers frozen goods.
# MAGIC 
# MAGIC In the next section, I try to separate out goods that aren't comparable by only including customers with a median goods temp in the same bucket. The buckets are defined as ultra cold (<0 deg F), frozen (0 deg F to 32 deg F), fresh (32 deg F to 40 deg F), not refrigerated (>= 40 deg F). This is an improvement, but further improvments could be made to split by goods, dynamic temperature ranges (rather than fixed buckets), etc.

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

cleaned_inventory.display()

# COMMAND ----------

# MAGIC %md ### Focus on relevant facilities

# COMMAND ----------

facilities = (cleaned_inventory
              .filter(col('focus_customer') != lit('other'))
              .select('facility_id','state','name')
              .dropDuplicates(['facility_id'])
              .toPandas()
             )
facilities_list = [*facilities.facility_id.astype(str).values]
facilities_dict = facilities.set_index('facility_id').to_dict()['name']

# COMMAND ----------

inventory = (cleaned_inventory
             .filter(col('facility_id').isin(facilities_list))
            )

inv_sum = (inventory
           .groupBy('focus_customer','facility_id','state','name')
           .agg(
               f.sum('quantity').alias('quantity'),
               f.expr('percentile(dwell_time, 0.5)').alias('median_dwell'),
               f.mean('front_temperature').alias('avg_front_temp'),
               f.mean('middle_temperature').alias('avg_middle_temp'),
               f.mean('back_temperature').alias('avg_back_temp')
           )
          )
inv_sum_pd = inv_sum.toPandas()

# COMMAND ----------

inv_sum_pd.pivot_table(index=['facility_id','state','name'],
                       columns='focus_customer',
                       # this is pretty awful
                )

# COMMAND ----------

facs = lambda cust : inv_sum_pd[inv_sum_pd['focus_customer']==cust].facility_id.values
def pivot_single_cust_vs_other(customer, inv_sum_pd, facilities) : 
    """
    make a pivot table comparing single customer stats to all others in
    facilities it opperates in
    """
    f0 = (inv_sum_pd['facility_id'].isin(facilities))
    f1 = (inv_sum_pd['focus_customer'].isin(['other',customer]))
    subdf = inv_sum_pd[f0 & f1]
    piv = subdf.pivot_table(index=['facility_id','state','name'],
                            columns='focus_customer'
                           )
    return piv
def pivot_steps(cust) : 
    """
    run these in steps
    """
    fac = facs(cust)
    piv = pivot_single_cust_vs_other(cust, inv_sum_pd, fac)
    return fac, piv

def scatter_temp_dwell(cust, fac, temp='middle_temperature', ax=None) : 
    """
    plot customer comparing to others in facility
    """
    data = (inventory
            .filter(col('facility_id')==lit(str(fac)))
            .filter(col('focus_customer').isin([cust,'other']))
            .select(temp, 'dwell_time', 'focus_customer')
            .toPandas()
            .sample(frac=1, random_state=8943) # to mix up order
           )
    data = data
    sns.scatterplot(x=temp,y='dwell_time',data=data,hue='focus_customer',
                   marker='.', ax=ax, alpha=0.5,
                   )
    ax.set_title(facilities_dict[fac])

# COMMAND ----------

# MAGIC %md # General Mills
# MAGIC 
# MAGIC One could argue these goods move quicker through the CAT zones (CA, GA, PA) but only slightly.
# MAGIC 
# MAGIC The PA facility has higher temps but it may be due to goods mix

# COMMAND ----------

gm = 'General Mills, Inc.'
gm_fac,piv_gm = pivot_steps(gm)
piv_gm

# COMMAND ----------

fig, axs = plt.subplots(nrows=2, ncols=3, figsize=(18,10))
n = len(gm_fac)
for i, facility in enumerate(gm_fac) : 
    row, colm = i // 3, i % 3
    ax = axs[row, colm]
    scatter_temp_dwell(gm, facility, ax=ax)
plt.show()

# COMMAND ----------

# MAGIC %md #Nestle
# MAGIC 
# MAGIC Better dwell times in CA and slightly in VA (though not really in CAT zone)
# MAGIC 
# MAGIC Interesting temps in riverside, wonder why they are so high for back temp? not refrigerated?

# COMMAND ----------

nstl = 'Nestle'
nstl_fac, piv_nstl = pivot_steps(nstl)
piv_nstl

# COMMAND ----------

inventory.filter((col('focus_customer').isin(['Nestle','other'])) & (col('facility_id')==lit('476'))).display()

# COMMAND ----------

fig, axs = plt.subplots(nrows=1, ncols=3, figsize=(18,5))
# very annoying that the colors flip-flop
for i, facility in enumerate(nstl_fac) : 
    ax = axs[i]
    scatter_temp_dwell(nstl, facility, ax=ax)
plt.show()

# COMMAND ----------

# MAGIC %md # B&G Foods
# MAGIC 
# MAGIC Allentown goods are coming in really cold and staying for a long time
# MAGIC 
# MAGIC their goods are always colder than the facility they are going to

# COMMAND ----------

bng = customers[2]
bng_fac, bng_piv = pivot_steps(bng)
bng_piv

# COMMAND ----------

fig, axs = plt.subplots(nrows=2, ncols=3, figsize=(18,10))
for i, facility in enumerate(bng_fac) : 
    row, colm = i // 3, i % 3
    ax = axs[row, colm]
    scatter_temp_dwell(bng, facility, ax=ax)
plt.show()

# COMMAND ----------

# MAGIC %md # Cargill

# COMMAND ----------

cg = customers[3]
cg_fac, cg_piv = pivot_steps(cg)
cg_piv

# COMMAND ----------

fig, axs = plt.subplots(nrows=3, ncols=3, figsize=(18,18))
for i, facility in enumerate(cg_fac) : 
    row, colm = i // 3, i % 3
    ax = axs[row, colm]
    scatter_temp_dwell(cg, facility, ax=ax)
plt.show()

# COMMAND ----------

# MAGIC %md #Hormel Foods

# COMMAND ----------

hf = customers[4]
hf_fac, hf_piv = pivot_steps(hf)
hf_piv

# COMMAND ----------

fig, axs = plt.subplots(nrows=2, ncols=2, figsize=(18,10))
n = len(gm_fac)
for i, facility in enumerate(hf_fac) : 
    row, colm = i // 2, i % 2
    ax = axs[row, colm]
    scatter_temp_dwell(hf, facility, ax=ax)
plt.show()

# COMMAND ----------

# MAGIC %md # Conagra

# COMMAND ----------

ca = customers[5]
ca_fac, ca_piv = pivot_steps(ca)
ca_piv

# COMMAND ----------

fig, axs = plt.subplots(nrows=3, ncols=3, figsize=(18,18))
for i, facility in enumerate(ca_fac) : 
    row, colm = i // 3, i % 3
    ax = axs[row, colm]
    scatter_temp_dwell(ca, facility, ax=ax)
plt.show()

# COMMAND ----------

# MAGIC %md #Kroger

# COMMAND ----------

kg = customers[6]
kg_fac, kg_piv = pivot_steps(kg)
kg_piv

# COMMAND ----------

fig, axs = plt.subplots(nrows=1, ncols=3, figsize=(18,5))
for i, facility in enumerate(kg_fac) : 
    ax = axs[i]
    scatter_temp_dwell(kg, facility, ax=ax)
plt.show()

# COMMAND ----------

# MAGIC %md # Albertsons

# COMMAND ----------

absn = customers[7]
absn_fac, absn_piv = pivot_steps(absn)
absn_piv

# COMMAND ----------

fig, ax = plt.subplots(nrows=1, ncols=1, figsize=(6,5))    
scatter_temp_dwell(absn, absn_fac[0], ax=ax)
plt.show()

# COMMAND ----------

# MAGIC %md #Jasper Wyman & Son

# COMMAND ----------

jws = customers[8]
jws_fac, jws_piv = pivot_steps(jws)
jws_piv

# COMMAND ----------

fig, axs = plt.subplots(nrows=1, ncols=3, figsize=(18,5))
for i, facility in enumerate(jws_fac) : 
    ax = axs[i]
    scatter_temp_dwell(jws, facility, ax=ax)
plt.show()

# COMMAND ----------

# MAGIC %md # Facility Metrics
# MAGIC 
# MAGIC Some facilities are primarily fresh/frozen
# MAGIC 
# MAGIC Some have different rooms (see end of <a target="_blank" rel="noopener noreferrer" href="https://dbc-52ae8aa6-0ea9.cloud.databricks.com/?o=817889694835938#notebook/464119378850109/command/3592001750638309">03</a>)
# MAGIC 
# MAGIC Want to compare companies with similar goods based on temperature

# COMMAND ----------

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
facility_inbound_metrics.display()

# COMMAND ----------

# MAGIC %md Different facilities have different temp zones, so try to pick customers to compare with similar temp goods
# MAGIC 
# MAGIC cutoffs may not be ideal, could try to find similar "range" or something like that
# MAGIC 
# MAGIC customers included based on median of all temperature, <b>might need to find a better way to split out goods</b> (like goods type)
# MAGIC 
# MAGIC but for now it will do

# COMMAND ----------

cust_facility_inbound_metrics = (inventory
                                .groupBy('facility_id','name','state','warehouse_customer_name')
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
                                .sort(col('facility_id'),col('quantity').desc())
                               )
# can compare customers to similar customers in terms of inbound temps
cust_fac_ib_metrics = cust_facility_inbound_metrics.toPandas()
cust_facility_inbound_metrics.display()

# COMMAND ----------

cust_fac = cust_facility_inbound_metrics.select('facility_id','warehouse_customer_name','facility_storage_class')
inv_sum_class = (inventory
                 .join(cust_fac,['facility_id','warehouse_customer_name'])
                 .groupBy('focus_customer','facility_id','state','name','facility_storage_class')
                 .agg(
                     f.sum('quantity').alias('quantity'),
                     f.expr('percentile(dwell_time, 0.5)').alias('median_dwell'),
                     f.mean('front_temperature').alias('avg_front_temp'),
                     f.mean('middle_temperature').alias('avg_middle_temp'),
                     f.mean('back_temperature').alias('avg_back_temp'),
                     f.expr('percentile(middle_temperature,0.5)').alias('median_middle_temp')
                 )
                )
inv_sum_class_pd = inv_sum_class.toPandas()

# COMMAND ----------

inv_sum_class_pd.head()

# COMMAND ----------

# MAGIC %md ## Compare statistics again but only on customers in the same temperature bucket

# COMMAND ----------

def get_facility_temp_range(customer) : 
    """
    get the facility/storage class combo needed to filter out other goods types
    """
    return cust_fac_ib_metrics[cust_fac_ib_metrics['warehouse_customer_name']==customer][['facility_id','facility_storage_class']]

def get_comparisons(customer, inv_sum_class_pd) : 
    """
    limit inv_sum_class_pd to comparable customers
    """
    merge_df = get_facility_temp_range(customer)
    key_fields = ['facility_id','facility_storage_class']
    limited_df = inv_sum_class_pd.merge(merge_df, 
                                        left_on=key_fields,
                                        right_on=key_fields,
                                        how='inner'
                                       )
    return limited_df

def pivot_steps_similar(cust) : 
    """
    run these in steps
    """
    fac = facs(cust)
    compare_df = get_comparisons(cust, inv_sum_class_pd)
    piv = pivot_single_cust_vs_other(cust, compare_df, fac)
    return fac, piv
  
def customer_data(customer) : 
    """
    to do - make a plot comparing temp/dwell density for customer & other customers in same warehouse
    """
    sc_lookup = inv_sum_class.select('focus_customer','facility_id','facility_storage_class')
    data = (inventory
            .join(sc_lookup, ['focus_customer','facility_id'],'inner')
            .filter(col('focus_customer').isin([customer,'other']))
            .select('front_temperature','middle_temperature','back_temperature', 'dwell_time', 'focus_customer','facility_id','facility_storage_class')
            .toPandas()
            .sample(frac=1, random_state=8943) # to mix up order
           )
    data = get_comparisons(customer, data)
    return data

def density_compare_facility(facility, data, ax=None, plot_field='middle_temperature') : 
    """
    density plot to compare customer vs other with similar goods
    """
    plot_data = data[data['facility_id']==facility]
    sns.kdeplot(data=plot_data, x=plot_field, hue='focus_customer', ax=ax,
               #hue_order=
               common_norm=False)
    ax.set_title(facilities_dict[facility])


# COMMAND ----------

# MAGIC %md # General Mills v2
# MAGIC 
# MAGIC Comparing on similar temp goods in the facility
# MAGIC 
# MAGIC Often slightly better dwell times, compare to B&G foods

# COMMAND ----------

gm_fac_sim, gm_piv_sim = pivot_steps_similar(gm)
gm_piv_sim

# COMMAND ----------

fig, axs = plt.subplots(nrows=2, ncols=3, figsize=(18,10))
cd = customer_data(gm)
for i, facility in enumerate(gm_fac_sim) : 
    row, colm = i // 3, i % 3
    ax = axs[row, colm]
    density_compare_facility(facility, cd.dropna(), ax=ax)
plt.show()

# COMMAND ----------

fig, axs = plt.subplots(nrows=2, ncols=3, figsize=(18,10))
for i, facility in enumerate(gm_fac_sim) : 
    row, colm = i // 3, i % 3
    ax = axs[row, colm]
    density_compare_facility(facility, cd.dropna(), ax=ax, plot_field='dwell_time')
plt.show()

# COMMAND ----------

# MAGIC %md # Nestle v2
# MAGIC 
# MAGIC Comparing similar temp goods in the facility

# COMMAND ----------

nstl_fac_sim, nstl_piv_sim = pivot_steps_similar(nstl)
nstl_piv_sim

# COMMAND ----------

cd = customer_data(nstl)
fig, axs = plt.subplots(nrows=1, ncols=3, figsize=(18,5))
for i, facility in enumerate(nstl_fac_sim) : 
    ax = axs[i]
    density_compare_facility(facility, cd,  ax=ax)
plt.show()

# COMMAND ----------

fig, axs = plt.subplots(nrows=1, ncols=3, figsize=(18,5))
for i, facility in enumerate(nstl_fac_sim) : 
    ax = axs[i]
    density_compare_facility(facility, cd,  ax=ax, plot_field='dwell_time')
plt.show()

# COMMAND ----------

# MAGIC %md # B&G Foods v2
# MAGIC 
# MAGIC Similar temp goods
# MAGIC 
# MAGIC Always longer dwell times

# COMMAND ----------

bng_fac_sim, bng_piv_sim = pivot_steps_similar(bng)
bng_piv_sim

# COMMAND ----------

# MAGIC %md #Cargill v2
# MAGIC 
# MAGIC Compare similar temp goods
# MAGIC 
# MAGIC Though their frozen goods temps are slightly higher in Henderson & Manteca, they are moving the goods through quicker than average

# COMMAND ----------

cg_fac_sim, cg_piv_sim = pivot_steps_similar(cg)
cg_piv_sim

# COMMAND ----------

# MAGIC %md #Hormel Foods v2
# MAGIC 
# MAGIC Their fresh goods are cooler in KC & dwell shorter (not the case for Rochelle, but those are frozen & less risky)
# MAGIC 
# MAGIC Their fresh (risky) goods have better temps & dwell times, their frozen (less risky) goods stay longer and have higher temps
# MAGIC 
# MAGIC but if you use a loss aversion/ leaky relu type graph to weight the two the overall impact would be lower (potentially, one could say that, not sure if it is actuallly true)

# COMMAND ----------

hf_fac_sim, hf_piv_sim = pivot_steps_similar(hf)
hf_piv_sim

# COMMAND ----------

# MAGIC %md #Conagra v2

# COMMAND ----------

ca_fac_sim, ca_piv_sim = pivot_steps_similar(ca)
ca_piv_sim

# COMMAND ----------

# MAGIC %md #Kroger v2

# COMMAND ----------

kg_fac_sim, kg_piv_sim = pivot_steps_similar(kg)
kg_piv_sim

# COMMAND ----------

# MAGIC %md #Albertsons v2

# COMMAND ----------

absn_fac_sim, absn_piv_sim = pivot_steps_similar(absn)
absn_piv_sim

# COMMAND ----------

# MAGIC %md #Jasper Wyman & Son v2

# COMMAND ----------

jws_fac_sim, jws_piv_sim = pivot_steps_similar(jws)
jws_piv_sim

# COMMAND ----------

# MAGIC %md # Temp range by goods
# MAGIC 
# MAGIC For each customer & their goods, bucket the goods into categories so you can calculate amount of quantity by temp bucket
# MAGIC 
# MAGIC big customer - proportion in each temperature range & dwell times in there
# MAGIC 
# MAGIC customer that does one type of good
# MAGIC 
# MAGIC amount over 60 days (standard, but we could do more) as a metric
# MAGIC 
# MAGIC are the goods staying a short enough amount of time that they don't need a STP policy? "incidental" (anything under 2 week, 30 days, 60 days)

# COMMAND ----------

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
cust_goods_pd

# COMMAND ----------

lcm_hurricane = [47, 201, 46, 363]
lcm_states =  ['AK','CA','HI','OR','WA','MS','AR','MO','TN','KY','IN','IL']

# COMMAND ----------

cust_goods_pd.facility_storage_class.value_counts()

# COMMAND ----------

cust_goods_merge = cust_goods_metrics.select('product_description','warehouse_customer_name','facility_storage_class')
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

# COMMAND ----------

customer_stats = (inventory_bucket
                  .groupBy('focus_customer','facility_storage_class','cat_zone')
                  .agg(
                      f.expr('percentile(dwell_time, 0.5)').alias('median_dwell_time'),
                      f.expr('percentile(dwell_time, 0.9)').alias('pctl90_dwell_time'),
                      f.mean('dwell_time').alias('avg_dwell_time'),
                      f.expr('percentile(front_temperature, 0.5)').alias('median_back_temperature'),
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
customer_stats_pd = customer_stats.toPandas().set_index(['focus_customer','facility_storage_class','cat_zone'])

# COMMAND ----------

customer_stats_pd = customer_stats_pd.sort_index()

# COMMAND ----------

def get_customer_stats(customer) : 
    """
    get all statistics from previously made table & compare to other
    """
    return customer_stats_pd.loc[[customer,'other']].T

# COMMAND ----------

# MAGIC %md ## Company comparisons
# MAGIC 
# MAGIC It would be really cool to print out a summary of where they are better/worse based on highest volume

# COMMAND ----------

# MAGIC %md ## General Mills
# MAGIC 
# MAGIC All in CAT zone

# COMMAND ----------

get_customer_stats(gm)

# COMMAND ----------

df = get_customer_stats(gm)
np.argmax(df.loc['quantity','General Mills, Inc.']),df.loc['quantity','General Mills, Inc.']

# COMMAND ----------

# MAGIC %md ## Nestle

# COMMAND ----------

get_customer_stats(nstl)

# COMMAND ----------

# MAGIC %md ## B&G Foods

# COMMAND ----------

get_customer_stats(bng)

# COMMAND ----------

# MAGIC %md ## Cargill

# COMMAND ----------

get_customer_stats(cg)

# COMMAND ----------

# MAGIC %md ## Hormel Foods

# COMMAND ----------

get_customer_stats(hf)

# COMMAND ----------

# MAGIC %md ##Conagra

# COMMAND ----------

get_customer_stats(ca)

# COMMAND ----------

# MAGIC %md ## Kroger

# COMMAND ----------

get_customer_stats(kg)

# COMMAND ----------

# MAGIC %md ## Albertsons

# COMMAND ----------

get_customer_stats(absn)

# COMMAND ----------

# MAGIC %md ##Jasper Wyman & Son

# COMMAND ----------

get_customer_stats(jws)

# COMMAND ----------


