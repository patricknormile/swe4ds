# Databricks notebook source
# MAGIC %run "./lineage-config"

# COMMAND ----------

# MAGIC %md # Temperature characteristics of facility 117 (Charleston) & Inventory characteristics of facility 13 (McAllen)

# COMMAND ----------

try :
    temperature.unpersist()
    inventory.unpersist()
except :
    pass

temperature = sqlContext.sql('select * from parsyl.prod_bronze.lineage_device_data').cache()
temp_char = temperature.filter(col('facility_id')=='117').withColumn('month', f.last_day('recorded_at'))
inventory = sqlContext.sql('select * from parsyl.prod_bronze.lineage_inventory').cache()
inv_mcall = inventory.filter(col('facility_id') == '13').withColumn('dwell_time', f.datediff(col('shipped_datetime'),col('received_datetime')))

# COMMAND ----------

# MAGIC %md # McAllen

# COMMAND ----------

inv_mcall.groupBy('warehouse_customer_name').agg(f.sum('quantity').alias('quantity')).sort(col('quantity').desc()).display()

# COMMAND ----------

# MAGIC %md ## Add in probe temp indicators

# COMMAND ----------

temp_bounds = [-99999, -20,-10,0,10,20,32,40,45,50,99999]

bound_name = lambda x : repr(int(x)) if x >= 0 else f"minus{repr(int(abs(x)))}"

def get_names(lb,ub,temp_col) :
    """
    get the names to keep track
    """
    lb_name, ub_name = map(bound_name, [lb,ub])
    if lb <= -99999 :
        col_name = f"{temp_col}_less_than_{ub_name}"
    elif ub >= 99999 :
        col_name = f"{temp_col}_at_least_{lb_name}"
    else :
        col_name = f"{temp_col}_between_{lb_name}_{ub_name}"
    col_name_q = f"{col_name}_quantity"
    return col_name, col_name_q

def add_tb_col(df, lb, ub, temp_col) :
    """
    add indicator for temp probe if in range
    return df with new column
    temp_col can be ['front_temperature','middle_temperature','back_temperature','average_temperature']
    """
    col_name, col_name_q = get_names(lb,ub,temp_col)
    df = (df
          .withColumn(col_name, f.when((col(temp_col) < lit(ub)) & (col(temp_col) >= lit(lb)), lit(1.)).otherwise(lit(0.)))
          .withColumn(col_name_q, col(col_name) * col('quantity'))
         )
    return df

fields_row, fields_quantity = [], []
temp_cols = ['front_temperature','middle_temperature','back_temperature']
for j in temp_cols :
    for i, x in enumerate(temp_bounds[1:],1) :
        y = temp_bounds[i-1]
        cn, cnq = get_names(y,x,j)
        fields_row.append(cn)
        fields_quantity.append(cnq)
        inv_mcall = add_tb_col(inv_mcall, y, x, j)

# COMMAND ----------

aggdict = {x : [f.sum, x] for x in fields_quantity}
aggdict['quantity'] = [f.sum, 'quantity']
aggdict['mean_dwell_days'] = [f.mean,'dwell_time']
aggdict['std_dwell_days'] = [f.stddev,'dwell_time']
aggdict['count_distinct_products'] = [f.countDistinct,'product_code']
aggdict['count_inPO'] = [f.countDistinct, 'inbound_purchase_order_number']
aggdict['count_outSO'] = [f.countDistinct,'outbound_sales_order_number']

inv_mcall_agg = (inv_mcall
                 .groupBy('warehouse_customer_name')
                 .agg(
                     *(v[0](v[1]).alias(k) for k,v in aggdict.items())
                 )
                 .select(['warehouse_customer_name','quantity','mean_dwell_days','std_dwell_days','count_distinct_products',
                          'count_inPO','count_outSO',
                          (col('count_outSO').cast(DoubleType()) / col('count_inPO').cast(DoubleType())).alias('sales_order_per_purchase_order')
                         ] + [(col(x).cast(DoubleType()) / col('quantity').cast(DoubleType())).alias(x.replace('_',' ')) for x in fields_quantity])
                )

# COMMAND ----------

inv_mcall_agg.display() # export to csv

# COMMAND ----------

lineage_project_dir

# COMMAND ----------

(
    inv_mcall_agg
    .coalesce(1)
    .write
    .format('csv')
    .save(os.path.join(lineage_project_dir_spark, 'mcall_agg.csv'))
)

# COMMAND ----------

# MAGIC %md # Charleston

# COMMAND ----------

temp_bounds = [-99999, -20,-10,0,10,20,32,40,45,50,99999]
j = 'temperature'
fields_row , fields_quantity = [], []
temp_char = temp_char.withColumn('quantity',lit(1.))
for i, x in enumerate(temp_bounds[1:],1) :
    y = temp_bounds[i-1]
    cn, cnq = get_names(y,x,j)
    fields_row.append(cn)
    fields_quantity.append(cnq)
    temp_char = add_tb_col(temp_char, y, x, j)


# COMMAND ----------

temp_agg = (temp_char
            .groupBy('label','month')
            .agg(*(f.mean(c).alias(c) for c in fields_row), f.count('facility_id').alias('number_of_readings'))
            .sort(col('label'),col('month'))
           )
temp_agg.display()

# COMMAND ----------

df = temp_agg.toPandas().set_index(['label','month'])
df.to_csv(os.path.join(lineage_project_dir,'charleston_temp_agg.csv'), index=True, header=True)

# COMMAND ----------

from dbenv import public_url
public_url('lineage','charleston_temp_agg.csv')
