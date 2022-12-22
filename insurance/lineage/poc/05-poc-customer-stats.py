# Databricks notebook source
# MAGIC %pip install geopy
# MAGIC %pip install geopandas

# COMMAND ----------

# MAGIC %run "./lineage-config"

# COMMAND ----------

import geopy
import geopandas

# COMMAND ----------

# MAGIC %md # Notebook to explore the facility statistics of top POC customers

# COMMAND ----------

sov = (spark
           .read
           .format("csv")
           .option("delimiter", "\t")
           .option("header", "true")
           .load("dbfs:/FileStore/projects/users/amcdougal/lineage/Lineage_SOV_Values__21_22_xlsx___SOV_21_22.tsv"))

# COMMAND ----------

with open(os.path.join("/dbfs/FileStore/projects/users/pnormile/lineage/", 'customer_comparison_stats.pkl'), 'rb') as file : 
    customer_stats = pickle.load(file)
    
cleaned_inventory = (
    spark
    .read
    .format('delta')
    .option('header','true')
    .load(os.path.join("dbfs:/FileStore/projects/users/pnormile/lineage/", 'cleaned_inventory'))
)

customer_facility_metrics = (
    spark
    .read
    .format('delta')
    .option('header','true')
    .load(os.path.join("dbfs:/FileStore/projects/users/pnormile/lineage/", 'customer_by_facility_metrics'))
)

with open(os.path.join("/dbfs/FileStore/projects/users/pnormile/lineage/", 'wikipedia_customer_desc.pkl'), 'rb') as file : 
    wiki_summary = pickle.load(file)
    

# COMMAND ----------

# MAGIC %md ##General Dataset Statistics

# COMMAND ----------

inventory = sqlContext.sql("select * from prod_bronze.lineage_inventory").cache()
facility = sqlContext.sql("select * from prod_bronze.lineage_facility ").cache()
temp = sqlContext.sql("select * from prod_bronze.lineage_device_data").cache()


# COMMAND ----------

# MAGIC %md ## Select data for POC customers

# COMMAND ----------

poc_names = ['General Mills, Inc.','Nestle','B&G Foods, INC.', 'Cargill','Hormel Foods Corporation','Conagra Brands','Kroger Co.',"Albertson's Companies, Inc",
            'Jasper Wyman & Son']

# COMMAND ----------

facility_subset = (facility
                   .select(col('id').alias('facility_id'),'address','latitude','longitude','commodity','city','state','name')
                  )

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
inv_not_null = (inv_not_null
                .join(facility_subset, 'facility_id','inner')
                .select(select_fields)
                .withColumn('warehouse_customer_name',
                       f.when(col('warehouse_customer_name').like('General Mills%'), lit('General Mills, Inc.'))
                       .when(col('warehouse_customer_name').like('Nestle%'), lit('Nestle'))
                       .when(col('warehouse_customer_name').like('Lactalis American%'), lit('Lactalis American Group, Inc.'))
                       .when(col('warehouse_customer_name').like('%J&J Snack%'), lit('J&J Snack Foods Corp.'))
                       .when(col('warehouse_customer_name').like('%Cargill%'), lit('Cargill'))
                       .when(col('warehouse_customer_name').like('%Conagra%'), lit('Conagra Brands'))
                       .when(col("warehouse_customer_name").like("Darigold%"), lit("Darigold"))
                        .when(col("warehouse_customer_name").like("Tyson%"), lit("Tyson"))
                       .otherwise(col('warehouse_customer_name'))
                     )
                .cache())

# COMMAND ----------

inv_not_null.filter(col("warehouse_customer_name").like('Jasper%')).display()

# COMMAND ----------

inv_not_null.display()

# COMMAND ----------

inv_not_null.groupBy("commodity").count().orderBy("count").display()

# COMMAND ----------

# MAGIC %md ### Statistics
# MAGIC - Number of facilities in LCM5 zones
# MAGIC - Dwell time in at risk zones vs not at risk zones
# MAGIC - Comparison of dwell times to the average customer
# MAGIC - Historical temp alarms compared to the average customer

# COMMAND ----------

# MAGIC %md #### LCM zones
# MAGIC Should verify the definition of the hurricane zone. Definition in https://docs.google.com/document/d/1pNP8vpmhZV1dcZziFLQzFzpU8jFadN18g9EfupR6b4k/edit is vague and the map splits states. In particular, I wonder about the two facilities in Texas on the Gulf.

# COMMAND ----------

lcm_hurricane = [47, 201, 46, 363]
lcm_states =  ['AK','CA','HI','OR','WA','MS','AR','MO','TN','KY','IN','IL']

# COMMAND ----------

poc_customer = customer_facility_metrics.withColumn("lcm", f.when(col("facility_id").isin(lcm_hurricane) | col("state").isin(lcm_states), lit(1)).otherwise(lit(0)))

poc_inventory = inv_not_null.withColumn("lcm", f.when(col("facility_id").isin(lcm_hurricane) | col("state").isin(lcm_states), lit(1)).otherwise(lit(0)))

# COMMAND ----------

try : inv_new.unpersist()
except : pass
inv_new = (poc_inventory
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
                   .withColumn('custs_warehouse', f.count('row_count').over(w0))
                   .select('warehouse_customer_name','facility_id')
                  )


cust_cat = (inv_new
              .join(cust_fac_filter, ['warehouse_customer_name','facility_id'],'inner')
              .withColumn('warehouse_customer_name',
                f.when(col('warehouse_customer_name').like('General Mills%'), lit('General Mills, Inc.'))
                .when(col('warehouse_customer_name').like('Nestle%'), lit('Nestle'))
                .when(col('warehouse_customer_name')=='Lactalis American Group, Inc. dba Stonyfield Farm, Inc./PO 4503022568', lit('Lactalis American Group, Inc.'))
                .when(col('warehouse_customer_name').like('%J&J Snack%'), lit('J&J Snack Foods Corp.'))
                .when(col('warehouse_customer_name').like('Cargill%'), lit('Cargill'))
                .otherwise(col('warehouse_customer_name'))
               )
              .groupBy('warehouse_customer_name','lcm')
              .agg(
                  f.countDistinct('facility_id').alias('n_facility'),
                  f.expr('percentile(dwell_time, 0.5)').alias('median_dwell_custlcm'),
                  f.expr('percentile(dwell_time, 0.8)').alias('pctl80_dwell_custlcm'),
                  f.expr('percentile(dwell_time, 0.9)').alias('pctl90_dwell_custlcm'),
                  f.sum('quantity').alias('quantity_custlcm'),
                  f.mean('temp_column').alias('temp_mean_custlcm'),
                  f.stddev('temp_column').alias('temp_std_custlcm'),
                  f.count('product_code').alias('row_count_custlcm'),
                  f.countDistinct('product_code').alias('distinct_product_code_custlcm'),
                  f.countDistinct('product_description').alias('distinct_product_description_custlcm')
              )
             )

# COMMAND ----------

# MAGIC %md ##### Dwell time stats

# COMMAND ----------

print('POC Customer stats')
cust_cat.orderBy('warehouse_customer_name','lcm').filter(col("warehouse_customer_name").isin(poc_names)).display()

# COMMAND ----------

print('Overall customer stats')
cust_cat_tot = (inv_new
              .join(cust_fac_filter, ['warehouse_customer_name','facility_id'],'inner')
              .groupBy('lcm')
              .agg(
                  f.countDistinct('facility_id').alias('n_facility'),
                  f.expr('percentile(dwell_time, 0.5)').alias('median_dwell_custlcm'),
                  f.expr('percentile(dwell_time, 0.8)').alias('pctl80_dwell_custlcm'),
                  f.expr('percentile(dwell_time, 0.9)').alias('pctl90_dwell_custlcm'),
                  f.sum('quantity').alias('quantity_custlcm'),
                  f.mean('temp_column').alias('temp_mean_custlcm'),
                  f.stddev('temp_column').alias('temp_std_custlcm'),
                  f.count('product_code').alias('row_count_custlcm'),
                  f.countDistinct('product_code').alias('distinct_product_code_custlcm'),
                  f.countDistinct('product_description').alias('distinct_product_description_custlcm')
              )
             )
cust_cat_tot.display()

# COMMAND ----------

tot_dwell = (cust_cat_tot
                 .filter(col("lcm")==1)
                 .select("median_dwell_custlcm")
                 .collect()[0][0])
    
for c in poc_names:
    try:
        cust_dwell = (cust_cat
                          .filter((col("warehouse_customer_name")==c) & (col("lcm")==1))
                          .select("median_dwell_custlcm")
                          .collect()[0][0])

        dwell_diff_pct = round(100 * (tot_dwell - cust_dwell) / tot_dwell,2)
        print(f"Customer {c} has median dwell times in cat zone that are {dwell_diff_pct}% lower than the average customer")
    except:
        print(f"Customer {c} has no facilities in a cat zone.")
    

# COMMAND ----------

# MAGIC %md ##### Dwell time plots

# COMMAND ----------

retr = lambda x ,field ,lcm : (inv_new
                                    .filter((col('lcm')==lcm) & (col('warehouse_customer_name')==x))
                                    .select(field)
                                    .toPandas()
                                    .values
                                    .ravel()
                                   )

def get_subset_dists(compare_custs: list, lcm:int, field='dwell_time') : 
    """
    get the distribution of field by customers & compare to overall for cat vs non-cat risk.
    """
    dist_all = inv_new.filter(col('lcm')==lcm).select(field).toPandas().values.ravel()
    out = [retr(c,field, lcm) for c in compare_custs]
    out.append(dist_all)
    return out
    
def compare_dists(compare_custs : list, poc_list : list, lcm : int, field='dwell_time') : 
    """
    make a density plot of the different distributions
    """
    dists = get_subset_dists(compare_custs, lcm, field)
    fig, ax = plt.subplots()
    sns.kdeplot(dists[-1], ax=ax, fill=True)
    dists_poc = get_subset_dists(poc_list, lcm, field)
    for i in dists_poc[:-1] :
        sns.kdeplot(i, ax=ax)
    leg = poc_list + [f'All for lcm {lcm}']
    ax.set_xlim((-10, 150))
    ax.set_xlabel(field)
    plt.legend(leg)
    plt.show()

def plot_dwell_in_cat(lcm, df) : 
    """
    plot the dwell times in and out of cat zones
    compare dwell times 
    """
    cust_list = [*df[df['lcm']==lcm]['warehouse_customer_name'].values]
    poc_list = [*df[(df['lcm']==lcm) & 
                    (df['warehouse_customer_name'].isin(poc_names))]['warehouse_customer_name'].values]
    compare_dists(cust_list, poc_list, lcm, 'dwell_time')


df = (poc_customer
      .sort(col('row_count_custfac').desc())
      .select('facility_id','warehouse_customer_name','lcm')
      .dropDuplicates(['warehouse_customer_name','lcm'])
      .toPandas()
     )

print('CAT Risk')
plot_dwell_in_cat(1,df)

print('No CAT Risk')
plot_dwell_in_cat(0,df)

# COMMAND ----------

# MAGIC %md #### Seasonality of customers
# MAGIC Specifically in hurricane zones. Hurricane season is June 1 - Nov 30

# COMMAND ----------

inv_new.display()

# COMMAND ----------

inv_hurricane = (inv_new
                     .filter(col("warehouse_customer_name")!='nan')
                     .withColumn("hurricane",
                               f.when(col("facility_id").isin(lcm_hurricane), lit(1)).otherwise(lit(0)))
                     .withColumn("hurricane_start",
                               f.to_timestamp(f.concat(lit("06-01-"),f.date_format(col("received_datetime"),"y")),'MM-dd-yyyy'))
                     .withColumn("hurricane_end",
                               f.to_timestamp(f.concat(lit("11-30-"),f.date_format(col("shipped_datetime"),"y")),'MM-dd-yyyy'))
                     .withColumn("n_hurricane",
                               f.greatest(f.datediff(f.least(col("hurricane_end"),col("shipped_datetime")),f.greatest(col("hurricane_start"),col("received_datetime"))),lit(0)))
                      .withColumn('storage_class',
                                        f.when(col('middle_temperature') < lit(0), lit('ultra cold'))
                                        .when(col('middle_temperature') < lit(32), lit('frozen'))
                                        .when(col('middle_temperature') < lit(40), lit('fresh'))
                                        .when(col('middle_temperature') >= lit(40), lit('not refrigerated'))
                                        .otherwise(lit('unknown')))).cache()

                    


# COMMAND ----------

inv_hurricane.display()

# COMMAND ----------

# MAGIC %md ##Statement of Value
# MAGIC Value of goods within each facility. Translate to estimated $ per unit within facilities. Then can translate to $ per customer across all facilities. <br>
# MAGIC How to translate this to premium per customer? <br>
# MAGIC Get a premium per $ value of good. 

# COMMAND ----------

facility_subset.display()

# COMMAND ----------

# Match to facilities in available data. Use street addresses

# If street address doesn't work, use City as the facility name


facility_subset = (facility
                   .select(col('id').alias('facility_id'),'address','latitude','longitude','commodity','city','state','name')
                   .withColumn("address_long", f.concat("address",lit(", "),"city", lit(", "), "state"))
                  )

sov_clean = (sov
                .select("Address","City","State","Zip","Country","Contents")
                .withColumn("replacement_cost",f.regexp_replace(col("Contents"), "[\$#,]", "").cast("double"))
                .withColumn("address", f.regexp_replace(col("Address"), "[\$#,.]", ""))
                .withColumn("address_long", f.concat("address",lit(", "),"City", lit(", "), "State"))
                .withColumn("row_id", f.monotonically_increasing_id()))
sov_agg = (sov_clean
              .groupBy("address_long")
              .agg(
                  f.sum(col("replacement_cost")).alias("replacement_cost"),
                  f.max(col("row_id")).alias("row_id"))
              .join(facility_subset, on=["address_long"], how="left"))

# COMMAND ----------

# Manually assign the missing. Dictionary of facility row in sov: facility id
facility_map = {156:8,
               40:12,
               88:13,
               92:18,
               69:19,
               75:20,
               73:22,
               59:23,
               9:27,
               67:28,
               66:30,
               68:31,
               58:32,
               86:35,
               85:36,
               84:37,
               83:41,
                62:42,
                61:43,
                50:46,
                79:47,
                102:48,
                5:59,
                22:60,
                91:87,
                90:115,
                87:144,
                120:167,
                121:168,
                129:182,
                203:363,
                235:438,
                231:446,
                237:476,
                295:477,
                296:478,
                30:758,
                29:759
                }

# COMMAND ----------

def fill_facility_id(facility_id, row_id):
    # Function to fill in missing facility ids using the dictionary key.
    if not facility_id:
        try: 
            facility_id = facility_map[row_id]
            return facility_id
        except:
            return None
        
    return facility_id

fill_facility_spark = f.udf(fill_facility_id)
clean_replacement = f.udf(lambda x: x if x and x>0 else None)
sov_final = (sov_agg
                .withColumn("facility_id", fill_facility_spark(col("facility_id"),col("row_id")))
                .withColumn("replacement_cost", clean_replacement(col("replacement_cost")))).cache()

# COMMAND ----------

# MAGIC %md #### Tried using city as a proxy for name but it caused a lot of issues when there are multiple facilities in the same city.

# COMMAND ----------

"""def choose_id(id1, id2):
    # Function to choose which facility id to use. 
    # Found facility ids via two methods: Matching by street address and matching using the facility's city as the facility name.
    final = None
    if id1:
        #Default to the first id because it is done with address and is more accurate.
        final = id1
    elif id2:
        final = id2
    return final

choose_id_spark = f.udf(choose_id)
clean_replacement = f.udf(lambda x: x if x and x>0 else None)
sov_final = (sov_agg
                .withColumn("facility_id", choose_id_spark(col("facility_id"),col("facility_id2")))
                .withColumn("replacement_cost", clean_replacement(col("replacement_cost"))))"""

# COMMAND ----------

# MAGIC %md #### Tried using LAT/LONG for linking.
# MAGIC Failed. A lot of the addresses don't have a lat/long and there's enough differences in the provided coords and the calculated coords that it's hard to compare facilities within the same city.

# COMMAND ----------

"""from geopy.extra.rate_limiter import RateLimiter
from geopy.geocoders.nominatim import Nominatim
locator = Nominatim(user_agent="myGeocoder")
geocode = RateLimiter(locator.geocode, min_delay_seconds=1)


sov_clean = (sov
                .select("Address","City","State","Zip","Country","Total Contents Replacement Cost")
                .withColumn("replacement_cost",f.regexp_replace(col("Total Contents Replacement Cost"), "[\$#,]", "").cast("double"))
                .withColumn("address_long", f.concat("Address",lit(", "),"City", lit(", "), "State", lit(", "), "Zip", lit(", "), "Country"))
            ).toPandas()

sov_clean['location'] = sov_clean['address_long'].apply(geocode)
sov_clean['point'] = sov_clean['location'].apply(lambda loc: tuple(loc.point) if loc else None)
sov_clean['latitude'] = sov_clean['point'].apply(lambda x: x[0] if x else None)
sov_clean['longitude'] = sov_clean['point'].apply(lambda x: x[1] if x else None)

sov_clean.to_csv("/dbfs/FileStore/projects/users/amcdougal/lineage/statements_of_value_clean.csv",index=False)"""

# COMMAND ----------

# MAGIC %md ## Risk Reduction
# MAGIC The new approach is to calculate the percent reduction in expected losses due to the additional information we have via Lineage. We do not know the expected losses but we can assume the median of the overall Lineage dataset for any qunatity represents the condition that results in the expected number of losses when UWs are calculating their premiums / overal policies. <br>
# MAGIC The reduction can be broken into two halves: CAT losses and non-CAT losses. 
# MAGIC - CAT loss risk reduction can be split into:
# MAGIC   - lower dwell times in CAT zones compared to the industry standard
# MAGIC   - lower fraciton of goods stored in CAT zones compared to the industry standard.
# MAGIC - non-CAT loss risk reduction is based on percent of goods that are frozen / ultra frozen compared to the industry standard.

# COMMAND ----------

general_stats =  (inv_hurricane
                .filter(col("received_datetime") >= f.to_timestamp(lit('01-01-2021'),'MM-dd-yyyy'))
                .withColumn("dwell_quantity", col("quantity")*col("dwell_time"))
                .groupBy("warehouse_customer_name")
                .agg(
                    f.sum("quantity").alias("quantity_tot"),
                     (f.sum("dwell_quantity")/f.sum("quantity")).alias("dwell_overall")))
general_stats_byfacility =  (inv_hurricane
                .filter(col("received_datetime") >= f.to_timestamp(lit('01-01-2021'),'MM-dd-yyyy'))
                .withColumn("dwell_quantity", col("quantity")*col("dwell_time"))
                .groupBy("warehouse_customer_name","facility_name")
                .agg(
                    f.sum("quantity").alias("quantity"),
                    (f.sum("dwell_quantity")/f.sum("quantity")).alias("dwell"))
                 .join(general_stats, on="warehouse_customer_name", how="inner")
                  .withColumn("frac_pallets", col("quantity")/col("quantity_tot"))).cache()
                   

# COMMAND ----------

general_stats_byfacility.filter(col("warehouse_customer_name").isin(['Jasper Wyman & Son','General Mills, Inc.', 'John Soules Foods, Inc.','Slade Gorton & Co.','Columbia Fruit, LLC', 'Dole Packaged Foods - 1412', 'US Foods, Inc.','Del Monte Foods INC','Darigold','Tyson','Nestle','Tri-Union Seafoods, LLC dba Chicken Of The Sea Frozen Food'])).display()

# COMMAND ----------

hurricane_cust = (inv_hurricane
                   .filter((col("lcm")==1) & (col("received_datetime") >= f.to_timestamp(lit('01-01-2021'),'MM-dd-yyyy')))
                   .withColumn("dwell_quantity", col("quantity")*col("dwell_time"))
                   .groupBy("warehouse_customer_name")
                   .agg(
                       f.sum("quantity").alias("quantity_cat_tot"),
                       (f.sum("dwell_quantity")/f.sum("quantity")).alias("mean_cat_dwell")))
fresh_cust = (inv_hurricane
                  .filter((col("storage_class")=='fresh') & (col("received_datetime") >= f.to_timestamp(lit('01-01-2021'),'MM-dd-yyyy')))
                  .withColumn("dwell_quantity", col("quantity")*col("dwell_time"))
                   .groupBy("warehouse_customer_name")
                  .agg(
                      f.sum("quantity").alias("fresh_quantity"),
                      (f.sum("dwell_quantity")/f.sum("quantity")).alias("mean_fresh_dwell")))

frozen_cust = (inv_hurricane
                  .filter((col("storage_class")=='frozen') & (col("received_datetime") >= f.to_timestamp(lit('01-01-2021'),'MM-dd-yyyy')))
                  .withColumn("dwell_quantity", col("quantity")*col("dwell_time"))
                   .groupBy("warehouse_customer_name")
                  .agg(
                      f.sum("quantity").alias("frozen_quantity"),
                      (f.sum("dwell_quantity")/f.sum("quantity")).alias("mean_frozen_dwell")))

ultrafrozen_cust = (inv_hurricane
                  .filter((col("storage_class")=='ultra cold') & (col("received_datetime") >= f.to_timestamp(lit('01-01-2021'),'MM-dd-yyyy')))
                  .withColumn("dwell_quantity", col("quantity")*col("dwell_time"))
                   .groupBy("warehouse_customer_name")
                  .agg(
                      f.sum("quantity").alias("ultrafrozen_quantity"),
                      (f.sum("dwell_quantity")/f.sum("quantity")).alias("mean_ultrafrozen_dwell")))
                  
                   
all_cust =  (inv_hurricane
                .filter(col("received_datetime") >= f.to_timestamp(lit('01-01-2021'),'MM-dd-yyyy'))
                .withColumn("dwell_quantity", col("quantity")*col("dwell_time"))
                .groupBy("warehouse_customer_name")
                .agg(
                    f.sum("quantity").alias("quantity_tot"),
                    (f.sum("dwell_quantity")/f.sum("quantity")).alias("dwell_overall"))
                .join(hurricane_cust, on="warehouse_customer_name", how="left")
                .join(fresh_cust, on="warehouse_customer_name", how="left")
                .join(frozen_cust, on="warehouse_customer_name", how="left")
                .join(ultrafrozen_cust, on="warehouse_customer_name", how="left")
                .fillna(0, subset=["quantity_cat_tot"])
                .withColumn("cat_frac", col("quantity_cat_tot")/col("quantity_tot"))
                .withColumn("ultra_v_frozen", col("ultrafrozen_quantity")/(col("ultrafrozen_quantity")+col("frozen_quantity"))))
                   
              

# COMMAND ----------

all_cust.display()

# COMMAND ----------

## Assumptions

#Percent of premium that is for CAT risk
cat_pct = 0.6

#Assumed dwell time of CAT goods in days. Only for customers with some goods in CAT zones.
dwell_time_avg = hurricane_cust.agg(f.percentile_approx("mean_cat_dwell", [0.5])).collect()[0][0][0]
print(f"Assumed median dwell time per pallete in CAT zone = {dwell_time_avg}")
dwell_time_avg = 30

dwell_time_avg_everyone = all_cust.agg(f.percentile_approx("dwell_overall", [0.5])).collect()[0][0][0]
print(f"Assumed median dwell time per pallete overall = {dwell_time_avg_everyone}")
dwell_time_avg_everyone = 30

#Assumed fraction of goods in CAT zones.
cat_frac_avg = all_cust.agg(f.percentile_approx("cat_frac", [0.5])).collect()[0][0][0]
print(f"Assumed median fraction of palletes in CAT zone = {cat_frac_avg}")

#Assumed that insurers think all frozen goods are at same level and are not accounting for less risky ultra frozen.
#Assume that of the 40% nonCAT risk, the following fraction of that risk is due to temperature excursions.
temp_risk = 0.1


# COMMAND ----------

hurricane_cust.toPandas().mean_cat_dwell.describe()

# COMMAND ----------

hurricane_cust.toPandas().mean_cat_dwell.hist()

# COMMAND ----------

all_cust.toPandas().cat_frac.describe()

# COMMAND ----------

all_cust.toPandas().cat_frac.hist()

# COMMAND ----------

all_cust.toPandas().ultra_v_frozen.hist()

# COMMAND ----------

# If things are the status quo, the loss in a given category should be 1. Aka no change in the expected claims.
loss_redux = (all_cust
                 .fillna(0,subset="ultra_v_frozen")
                 .withColumn("dwell_loss", col("mean_cat_dwell")/lit(dwell_time_avg))
                 .fillna(1, subset="dwell_loss")
                 .withColumn("frozen_loss", (col("ultra_v_frozen")*.5 + (1-(col("ultra_v_frozen")))))
                 .withColumn("tot_reduction_in_claims", lit(1) - (lit(1.-cat_pct)*(lit(1.-temp_risk) + lit(temp_risk)*col("frozen_loss")) + lit(cat_pct)*col("dwell_loss")))).cache()

# COMMAND ----------

loss_redux.display()

# COMMAND ----------

# MAGIC %md The goods loss isn't very reliable because lots of customers have either all goods in CAT or all goods in non-CAT. This makes the median comparison kind of suspicious given the shape of the distribution.

# COMMAND ----------

loss_redux_pd = loss_redux.toPandas()
fig,ax = plt.subplots(figsize=(10,5))
loss_redux_pd.tot_reduction_in_claims.hist(bins=50,ax=ax)
#ax.set_xlim([])

# COMMAND ----------

loss_redux_pd.tot_reduction_in_claims.describe()

# COMMAND ----------

loss_redux.filter(col("warehouse_customer_name").isin(['Jasper Wyman & Son','General Mills, Inc.', 'John Soules Foods, Inc.','Slade Gorton & Co.','Columbia Fruit, LLC', 'Dole Packaged Foods - 1412', 'US Foods, Inc.','Del Monte Foods INC','Darigold, Inc.','Nestle','Darigold','Tyson','Tri-Union Seafoods, LLC dba Chicken Of The Sea Frozen Food'])).display()

# COMMAND ----------

top_customers = (inv_not_null
                    .filter(col("warehouse_customer_name")!='nan')
                    .groupBy("warehouse_customer_name")
                    .agg(
                        f.sum("quantity").alias("tot_quantity"))
                    .sort(col("tot_quantity").desc())
                    .select(col("warehouse_customer_name"))).collect()[:25]
top_customers = [x[0] for x in top_customers]

# COMMAND ----------

# MAGIC %md ### Total Market
# MAGIC For now we're just using the dwell times in CAT zones. 
# MAGIC Lnew = 0.4 * Lold (this portion is for nonCAT loses) + .6 * Lold * (average dwell time / overall Lineage median dwell time)

# COMMAND ----------

# General stats for all Lineage customers potential savings from CAT loss
loss_redux_pd.tot_reduction_in_claims.describe()

# COMMAND ----------

#Stats for customers that have a recorded savings. E.g., are currently performing below the median.
good_cust = loss_redux.filter(col("tot_reduction_in_claims")>0)
print(f"% of customers with savings = {100* good_cust.count()/loss_redux.count()}")
good_cust.toPandas().tot_reduction_in_claims.describe()

# COMMAND ----------

good_cust.sort(col("tot_reduction_in_claims").desc()).display()

# COMMAND ----------

good_cust.toPandas().tot_reduction_in_claims.hist()

# COMMAND ----------

# General stats for all Lineage customers potential savings from CAT loss
loss_top25 = loss_redux.filter(col("warehouse_customer_name").isin(top_customers))
loss_top25.toPandas().tot_reduction_in_claims.describe()

# COMMAND ----------

loss_top25.display()

# COMMAND ----------

# MAGIC %md ## Premiums
# MAGIC New premium = original premium * percent of premium attributed to CAT * (fraction of goods in CAT zone / expected fraction of goods in dwell zone) * (total dwell time of shipments in CAT zone / expected dwell time of all shipments) + original premium * (1 - percent of premium attributed to CAT) <br> 
# MAGIC **or** <br>
# MAGIC Based on conversation with Jon, the typical process is to calculate a premium and then apply discounts or percent increases to that premium based on various factors that impact the exposure risk. Instead, I could just calculate a percent and make no assumptions about initial premium. <br> 
# MAGIC The formula for premium above is likely a bit too aggressive given that we're assuming 30 days. Instead, lets assume that it is instead a modifier for some maximum discount that Parsyl is willing to give for cat risk.<br><br>
# MAGIC **TO DO** <br>
# MAGIC - Confirm assumptions
# MAGIC - Add in seasonality / n_hurricane to the calculation <br> <br>
# MAGIC **Update**
# MAGIC Decided to leave out the adjustment for number of facilities in and out of CAT zones. If we're comparing to the status quo, the status quo is no facilities in CAT zones.

# COMMAND ----------

## Assumptions

#Percent of premium that is for CAT risk
cat_pct = 0.6

#Assumed dwell time of goods in days
dwell_time = inv_hurricane.approxQuantile("dwell_time", [0.5], 0.25)[0]
print(f"Assumed dwell time = {dwell_time}")


#premium
premium = 1e6

#Maximum discount for CAT dwell exposure reduction that Parsyl is willing to give.
max_discount = 0.15

#Alternate to include later:
#Calculate premium assuming an average rate of 0.34% of the total value of goods. 
premium_rate = 0.0034



# COMMAND ----------

cust_adj = (inv_hurricane
               .groupBy("warehouse_customer_name","lcm")
               .agg(
                   f.when(col("lcm") == 1, f.sum("quantity")).otherwise(lit(0)).alias("quantity_cat"),
                   f.sum("quantity").alias("quantity_tot"),
                   f.when(col("lcm") == 1, f.sum("dwell_time")).otherwise(lit(0)).alias("dwell_cat"),
                   f.sum("dwell_time").alias("dwell_tot"),
                   (f.count(lit(1))*lit(dwell_time)).alias("expected_dwell"),
                   f.when(col("lcm") == 1, f.sum("n_hurricane")).otherwise(lit(0)).alias("n_hurricane"))
               .withColumn("dwell_diff", col("expected_dwell") - col("dwell_tot"))
               .withColumn("cat_frac", col("quantity_cat")/col("quantity_tot")))
                   
cust_adj_2021 = (inv_hurricane
               .filter(col("received_datetime") >= f.to_timestamp(lit('01-01-2021'),'MM-dd-yyyy'))
               .groupBy("warehouse_customer_name","lcm")
               .agg(
                   f.when(col("lcm") == 1, f.sum("quantity")).otherwise(lit(0)).alias("quantity_cat"),
                   f.sum("quantity").alias("quantity_tot"),
                   f.when(col("lcm") == 1, f.sum("dwell_time")).otherwise(lit(0)).alias("dwell_cat"),
                   f.sum("dwell_time").alias("dwell_tot"),
                   (f.count(lit(1))*lit(dwell_time)).alias("expected_dwell"),
                   f.when(col("lcm") == 1, f.sum("n_hurricane")).otherwise(lit(0)).alias("n_hurricane"))
                .withColumn("cat_frac", col("quantity_cat")/col("quantity_tot")))



# COMMAND ----------

cust_adj.display()

# COMMAND ----------

#Average fraction of goods in a cat zone for all customers
frac_cat = (cust_adj
                   .groupBy("warehouse_customer_name")
                   .agg(
                       (f.sum(col("quantity_cat"))/f.sum(col("quantity_tot"))).alias("frac_goods_cat"))
                   .agg(f.mean(col("frac_goods_cat")))).collect()[0][0]
print(f"Average fraction of goods in CAT zones = {frac_cat}")

cust_premium = (cust_adj
                   .groupBy("warehouse_customer_name")
                   .agg(
                       (f.sum(col("quantity_cat"))/f.sum(col("quantity_tot"))).alias("frac_goods_cat"),
                       (f.sum(col("dwell_cat"))/f.sum(col("expected_dwell"))).alias("dwell_reduction"))
                   .withColumn("quantity_reduction", col("frac_goods_cat")/lit(frac_cat))
                   .withColumn("cat_risk_reduction", col("dwell_reduction")*col("quantity_reduction"))
                   .withColumn("new_premium", (col("cat_risk_reduction")*lit(premium)*lit(cat_pct) + (lit(1)-lit(cat_pct))*lit(premium)))
                   .withColumn("savings", lit(premium) - col("new_premium"))
                   .withColumn("new_premium_thousands", col("new_premium")/1000)
                   .withColumn("discount", (1-col("cat_risk_reduction"))*lit(max_discount))
                   .withColumn("new_premium_discounted", lit(premium) - lit(premium)*col("discount"))
               ).cache()
cust_premium_2021 =  (cust_adj_2021
                   .groupBy("warehouse_customer_name")
                   .agg(
                       (f.sum(col("quantity_cat"))/f.sum(col("quantity_tot"))).alias("frac_goods_cat"),
                       (f.sum(col("dwell_cat"))/f.sum(col("expected_dwell"))).alias("dwell_reduction"))
                   .withColumn("quantity_reduction", col("frac_goods_cat")/lit(frac_cat))
                   .withColumn("cat_risk_reduction", col("dwell_reduction")*col("quantity_reduction"))
                   .withColumn("new_premium", (col("cat_risk_reduction")*lit(premium)*lit(cat_pct) + (lit(1)-lit(cat_pct))*lit(premium)))
                   .withColumn("savings", lit(premium) - col("new_premium"))
                   .withColumn("discount", (1-col("cat_risk_reduction"))*lit(max_discount))
                   .withColumn("new_premium_discounted", lit(premium) - lit(premium)*col("discount"))
               ).cache()



# COMMAND ----------

cust_premium.toPandas().dwell_reduction.hist(bins=50)

# COMMAND ----------

cust_premium.toPandas().quantity_reduction.hist(bins=50)

# COMMAND ----------

cust_premium.toPandas().cat_risk_reduction.hist(bins=50)

# COMMAND ----------



# COMMAND ----------

cust_premium.display()

# COMMAND ----------

## Using the new premium formula
print(f"Total Savings for all Lineage customers = {cust_premium.agg(f.sum(col('savings'))).collect()[0][0]}")
print(f"Total Savings for all Lineage customers in 2021 = {cust_premium_2021.agg(f.sum(col('savings'))).collect()[0][0]}")
print(f"Median Savings for all Lineage customers in 2021 = {cust_premium_2021.approxQuantile('savings', [0.5], 0.25)[0]}")

# COMMAND ----------

print(f"Median risk reduction for all Lineage customers in 2021 = {cust_premium_2021.agg(f.mean(col('cat_risk_reduction'))).collect()[0][0]}")
pos_discount = (cust_premium_2021.filter(col("cat_risk_reduction")<1))
print(f"Median risk reduction for Lineage customers who would actually receive a discount in 2021 = {pos_discount.agg(f.mean(col('cat_risk_reduction'))).collect()[0][0]}")

# COMMAND ----------

## Percent discount off of some unknown premium. Assuming the max discount.
print(f"Median Discount for all Lineage customers in 2021 = {100 * cust_premium_2021.approxQuantile('discount', [0.5], 0.25)[0]}% off of initial premium")
## Our thought is that if customers don't receive a discount, they wont be interested and also are probably too much exposure for Parsyl to be interested.
pos_discount = (cust_premium_2021.filter(col("discount")>0))
print(f"Median Discount for Lineage customers who would actually receive a discount in 2021 = {100 * pos_discount.approxQuantile('discount', [0.5], 0.25)[0]}% off of initial premium")

# COMMAND ----------

print(f"# of Lineage customers who would receive a discount = {pos_discount.count()} ({100*pos_discount.count()/cust_premium_2021.count()})%")

# COMMAND ----------

cust_premium_2021.toPandas().discount.apply(lambda x: x*100).hist(bins=50)

# COMMAND ----------

fig,ax = plt.subplots(figsize=(10,5))
cust_premium.toPandas().new_premium_thousands.hist(bins=100,ax=ax)
ax.set_title("Histogram of Parsyl CAT Adjusted Premiums")
ax.plot([premium/1000]*800,range(0,800))
ax.set_xlim([0,500])
ax.set_ylim([0,700])
ax.set_xlabel("Premium (in thousands of USD)")

# COMMAND ----------

# MAGIC %md ### Percent Savings

# COMMAND ----------



# COMMAND ----------

# MAGIC %md ### High premium customers. 
# MAGIC Why so much higher? -> Higher because have longer dwell times than expected and all / most products in CAT zone warehouses. <br>
# MAGIC What do we do about insurance in these cases?

# COMMAND ----------

print(f"Fraction of customers with higher than standard premium = {cust_premium.filter(col('savings')<0).count()/cust_premium.count()}")

# COMMAND ----------

cust_premium.sort(col("new_premium").desc()).display()

# COMMAND ----------

cust_adj.filter(col("warehouse_customer_name").isin(["Fona International Inc.","Local & Western of Texas, Inc.","Delta Blue Blueberries","GoodRoad CiderWorks"])).display()

# COMMAND ----------

high_prem_cust = cust_premium.filter(col('savings')<0)
cust_adj_high = cust_adj.join(high_prem_cust.select(col("warehouse_customer_name")), ["warehouse_customer_name"]).toPandas()
high_prem_cust = high_prem_cust.toPandas()

# COMMAND ----------

# Almost all have all goods in CAT warehouses
high_prem_cust.frac_goods_cat.describe()

# COMMAND ----------

cust_adj_high.dwell_diff.hist()

# COMMAND ----------

cust_adj_high.dwell_diff.describe()

# COMMAND ----------

# MAGIC %md ### Jasper Wyman & Son
# MAGIC Our original quoted value was $287,000

# COMMAND ----------

def customer_premiums(customer):
    cust_adj.filter(col("warehouse_customer_name")==customer).display()
    cust_premium_2021.filter((col("warehouse_customer_name")==customer)).display()
    inv_cust = inv_hurricane.filter(col("warehouse_customer_name")==customer).toPandas()
    fig,ax = plt.subplots(figsize=(10,5))
    inv_cust[inv_cust.lcm==0].dwell_time.hist(ax=ax,label='non-CAT',bins=20,alpha=0.7,color='red')
    inv_cust[inv_cust.lcm==1].dwell_time.hist(ax=ax,label='CAT',bins=20,alpha=0.7,color='green')
    ax.set_title(f"Histogram of {customer} Dwell Times")
    ax.set_xlabel("Dwell Times (days)")
    fig.legend()
    count_range = range(0,7000)
    ax.plot([dwell_time]*len(count_range),count_range)
    

# COMMAND ----------

287000*.143694

# COMMAND ----------

customer_premiums('Jasper Wyman & Son')

# COMMAND ----------

# MAGIC %md ### General Mills

# COMMAND ----------

customer_premiums('General Mills, Inc.')

# COMMAND ----------

# MAGIC %md ### Other POC Customers

# COMMAND ----------

for c in poc_names:
    customer_premiums(c)

# COMMAND ----------

customer = "General Mills, Inc."
cust_adj.filter(col("warehouse_customer_name")==customer).display()
cust_premium_2021.filter((col("warehouse_customer_name")==customer)).display()
inv_cust = inv_hurricane.filter(col("warehouse_customer_name")==customer).toPandas()
fig,ax = plt.subplots(figsize=(10,5))
inv_cust[inv_cust.lcm==1].dwell_time.hist(ax=ax,label='CAT',bins=20,alpha=0.7,color='green')
inv_cust[inv_cust.lcm==0].dwell_time.hist(ax=ax,label='non-CAT',bins=50,alpha=0.7,color='red')
ax.set_title(f"Histogram of {customer} Dwell Times")
ax.set_xlabel("Dwell Times (days)")
fig.legend()
count_range = range(0,500000)
ax.plot([dwell_time]*len(count_range),count_range)
    

# COMMAND ----------

# MAGIC %md ## Lineage Savings
# MAGIC Ideally an estimate of percentage of customer business that is with Lineage vs not with Lineage. <br> <br>
# MAGIC 
# MAGIC Can we back into this for Jasper Wyman & Son using the quantities of products and estimated whole-sale prices?

# COMMAND ----------

#Wyman Products
(inv_new
     .filter(col("warehouse_customer_name")=='Jasper Wyman & Son')
     .groupBy("product_description")
     .agg(
         f.sum(col("quantity")).alias("tot_product"))
     .sort(col("tot_product").desc())
     .display())

# COMMAND ----------

# MAGIC %md Don't think so. I can barely tell what these products are / their overall measurements

# COMMAND ----------

# MAGIC %md ## Total Addressable Market Number
# MAGIC Estimate total premium being paid by Lineage customers. Use to make an estimate of the total opportunity if we win e.g., 80% of all customers who are overpaying for CAT by at least 20% <br>
# MAGIC 
# MAGIC Calculate premium assuming an average rate of 0.34% of the total value of goods. <br>
# MAGIC Total value of goods per facility can be calculated based on the SOV. SOV gives the point in time replacement cost of all goods for 2021. <br> <br>
# MAGIC 
# MAGIC Based on plots below, I'm not sure if there's much support for using SOV as proxy for cost of commodity. There isn't much of a correlation between average daily contents quantity and replacement costs.

# COMMAND ----------

#Calculate the daily contents of each facility.
import datetime as dt
timerange = pd.date_range(start=dt.datetime(2021,1,1,0,0,0), end=dt.datetime(2021,12,31,0,0,0), freq='1D')
timestamps = [int(x) for x in timerange.values.astype(np.int64) // 10 ** 9]
date_range = (spark.createDataFrame(timestamps, IntegerType())
    .withColumn('value_date', f.from_unixtime('value'))
    .drop('value')
    .withColumnRenamed('value_date', 'date'))

join_condition = [date_range.date.between(inv_hurricane.received_datetime, inv_hurricane.shipped_datetime)]
daily_contents = (date_range
                     .join(inv_hurricane, join_condition)
                     .groupBy("facility_id","date")
                     .agg(
                         f.sum(col("quantity")).alias("quantity")))
contents_costs = (daily_contents
                     .groupBy("facility_id")
                     .agg(
                         f.mean(col("quantity")).alias("avg_quantity"),
                         f.stddev(col("quantity")).alias("std_quantity"),
                         f.expr('percentile(quantity, 0.5)').alias("median_quantity"))
                     .join(
                          (sov_final
                               .dropna(subset=["facility_id","replacement_cost"],how="any")
                               .select("replacement_cost","facility_id"))
                         , ["facility_id"], "inner")
                     .withColumn("cost_per_quantity", col("replacement_cost")/col("avg_quantity"))
                     .withColumn("premium_per_quantity", col("cost_per_quantity")*lit(premium_rate))).cache()

# COMMAND ----------

(
    contents_costs
    .write
    .format('delta')
    .option('header','true')
    .option("mergeSchema", "true")
    .mode('overwrite')
    .save(os.path.join(lineage_project_dir_spark, 'contents_costs_new'))
)


# COMMAND ----------

# Plot of quantity vs replacement cost per day for all facilities.
contents_plotting = contents_costs.toPandas()
contents_plotting['replacement_cost'] = contents_plotting.replacement_cost.astype(float)
fig,ax = plt.subplots(figsize=(15,5))
contents_plotting.plot(x="replacement_cost",y="avg_quantity",kind='scatter',ax=ax)
ax.set_xlim([0,100000])

# COMMAND ----------

contents_plotting.premium_per_quantity.hist(bins=50)

# COMMAND ----------

contents_plotting.premium_per_quantity.describe()

# COMMAND ----------



# COMMAND ----------



# COMMAND ----------

customers = ['General Mills, Inc.','Nestle','B&G Foods, INC.', 'Cargill','Hormel Foods Corporation','Conagra Brands','Kroger Co.',"Albertson's Companies, Inc",
            'Jasper Wyman & Son',]
jsf = 'John Soules Foods, Inc.'
customers.append(jsf)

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

# Stats for difference in median

from scipy.stats import kruskal, mannwhitneyu, chisquare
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
    with open(os.path.join( '/dbfs/FileStore/projects/users/pnormile/lineage/stats_dict.pkl','stats_dict.pkl'), 'rb') as file : 
        stat_dict = pickle.load(file)
        
temp_classes = ['ultra cold','frozen','fresh','not refrigerated','unknown']
def retrieve_stat(series, value) : 
    try : 
        out = series.loc[value]
    except KeyError : 
        out = 0
    return out
def compare_arrays(customer, other, temps = temp_classes) : 
    """
    make arrays with same index on comparison fields to compare statistics & dist
    """
    l_cust, l_other = [], []
    for tc in temp_classes :
        add_c = retrieve_stat(customer, tc)
        add_o = retrieve_stat(other, tc)
        l_cust.append(add_c)
        l_other.append(add_o)
    return np.array(l_cust), np.array(l_other)

# COMMAND ----------

temp_classes = ['ultra cold','frozen','fresh','not refrigerated','unknown']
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
      
    def compare_fresh_frozen_dist(self, cat=None, temps = temp_classes) : 
        """
        compare distribution vs all other customers
        either cat/non-cat or all (cat==None)
        """
        assert cat in [0,1,None]
        all_stats = self.stats.loc['quantity']
        customer_stats = all_stats.loc[self.customer]
        other_stats = all_stats.loc['other']
        if cat in [0,1] :
            customer_stats = customer_stats.loc[cat]
            other_stats = other_stats.loc[cat]
        else : 
            customer_stats = customer_stats.groupby(pd.Grouper(level='facility_storage_class')).sum()
            other_stats = other_stats.groupby(pd.Grouper(level='facility_storage_class')).sum()
        self.temp_classes = temps
        self.customer_quantity, self.other_quantity = compare_arrays(customer_stats, other_stats, temps)
        return self.customer_quantity, self.other_quantity
    
    def show_fresh_frozen_dist(self, cat=None, temps=temp_classes) : 
        """ get stats and compare """
        _, _ = self.compare_fresh_frozen_dist(cat, temps)
        compare_df = pd.DataFrame(zip(self.temp_classes, self.customer_quantity, self.other_quantity),
                                 columns = ['temperature','customer_quantity','other_quantity'])
        obs = self.customer_quantity
        exp = self.customer_quantity.sum() * (self.other_quantity / self.other_quantity.sum())
        chi2_stat, p_value = chisquare(obs, exp)
        compare_scale = compare_df.copy() 
        compare_scale['customer_quantity'] = compare_scale['customer_quantity']/compare_scale['customer_quantity'].sum()
        compare_scale['other_quantity'] = compare_scale['other_quantity']/compare_scale['other_quantity'].sum()
        if cat == 0 : 
            top_message = "Non-CAT Only"
        elif cat == 1 : 
            top_message = "CAT Only"
        else : 
            top_message = "All Exposures (CAT & Non-CAT)"
        print(top_message)
        print( compare_df)
        print("="*80)
        print("Chi^2 test")
        print(f"Statistic : {chi2_stat}, p-value : {p_value}")
        print("="*80)
        print('Frequencies')
        print(compare_scale)
        
default_stats = ['median_dwell_time','median_middle_temperature','median_front_temperature','median_back_temperature']
interested_stats = default_stats + ['quantity_more_than_60_days'] 

# COMMAND ----------

inventory_bucket.display()

# COMMAND ----------

inventory_bucket.filter(col("warehouse_customer_name")=='John Soules Foods, Inc.').groupBy("name","facility_storage_class").agg(f.sum("quantity").alias("quantity"), f.mean("dwell_time").alias("mean_dwell"), f.max("cat_zone").alias("CAT")).display()

# COMMAND ----------

#tot_goods = inventory_bucket.filter(col("warehouse_customer_name")=='General Mills, Inc.').agg(f.sum("quantity"))[0]
inventory_bucket.filter(col("warehouse_customer_name")=='General Mills, Inc.').groupBy("name","facility_storage_class").agg(f.sum("quantity").alias("quantity"), f.mean("dwell_time").alias("mean_dwell"), f.max("cat_zone").alias("CAT")).display()

# COMMAND ----------


