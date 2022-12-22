# Databricks notebook source
# MAGIC %run "./lineage-config"

# COMMAND ----------

try : temperature.unpersist()
except : pass
temperature = sqlContext.sql('select * from prod_bronze.lineage_device_data').withColumn('month', f.last_day('recorded_at')).cache()

# COMMAND ----------

temp_bounds = [-99999, -20,-15,-10,-5,0,5,10,15,20,25,30,35,40,45,50,99999]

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
         )
    return df


def add_names_bounds(df, bounds, temp_col) : 
    """
    add_tb_col for all bounds
    """
    fields_added = []
    for i, ub in enumerate(bounds[1:], 1) : 
        lb = bounds[i-1]
        cn, cnq = get_names(lb, ub, temp_col) 
        fields_added.append(cn)
        df = add_tb_col(df, lb, ub, temp_col)
    return fields_added, df

temp = temperature.select('facility_id','source_id','label','temperature','recorded_at','month')
added , temp = add_names_bounds(temp, temp_bounds, 'temperature')

# COMMAND ----------

temp.display()

# COMMAND ----------

temp_agg_device = (temp
                   .groupBy('facility_id','label','month')
                   .agg(*(f.mean(c).alias(c) for c in added), f.count('recorded_at').alias('number_of_readings'),
                       f.mean('temperature').alias('average_temp'), f.stddev('temperature').alias('stddev_temp'),
                       f.expr('percentile(temperature, 0.025)').alias('pctl_2_5_temp'),
                       f.expr('percentile(temperature, 0.975)').alias('pctl_97_5_temp'),
                       f.expr('percentile(temperature, 0.5)').alias('pctl_50_temp'))
                   .sort(col('facility_id'),col('label'),col('month'))
                  )

temp_agg_facility = (temp
                     .groupBy('facility_id','month')
                     .agg(*(f.mean(c).alias(c) for c in added), 
                          f.count('recorded_at').alias('number_of_readings'),
                          f.countDistinct('label').alias('number_devices'),
                          f.mean('temperature').alias('average_temp'), 
                          f.stddev('temperature').alias('stddev_temp'),
                          f.expr('percentile(temperature, 0.025)').alias('pctl_2_5_temp'),
                          f.expr('percentile(temperature, 0.975)').alias('pctl_97_5_temp'),
                          f.expr('percentile(temperature, 0.5)').alias('pctl_50_temp')
                         )
                     .sort(col('facility_id'),col('month'))
                    )

save_again = True

if save_again : 

    (
        temp_agg_device
        .write
        .format('delta')
        .mode('overwrite')
        .option('header','true')
        .option("overwriteSchema", "true")
        .save(os.path.join(lineage_project_dir_spark, 'facility_device_month_stats'))
    )

    (
        temp_agg_facility
        .write
        .format('delta')
        .mode('overwrite')
        .option('header','true')
        .option("overwriteSchema", "true")
        .save(os.path.join(lineage_project_dir_spark, 'facility_month_stats'))
    )

# COMMAND ----------

#temp_agg_facility.display()

# COMMAND ----------

big_facs = [str(x) for x in [12, 13, 22, 25, 26, 27, 28, 29, 30, 32, 35, 36, 38, 41, 42, 46, 47, 74, 144, 161, 167, 347, 363, 476]]
temp_agg_facility.filter(col('facility_id').isin(big_facs)).display()

# COMMAND ----------

temp_fac_df = temp_agg_facility.filter(col('facility_id').isin(big_facs)).toPandas()

# COMMAND ----------

temp_fac_df

# COMMAND ----------

name_map = {'25':'Mira Loma', '27':'Manteca', '28':'Louisville - Winstead','41':'Sunnyvale','42':'Geneva','47':'Allentown'}

def error_plot_facility(facility) : 
    """
    plot 95% CI for temp readings by facility
    """
    plt.figure(figsize=(15,6))
    flt = (temp_fac_df['facility_id']==facility)
    subdf = temp_fac_df[flt]
    x = subdf['month'].values
    y = subdf['pctl_50_temp'].values
    ylow = subdf['pctl_2_5_temp'].values.reshape((-1,1))
    yhigh = subdf['pctl_97_5_temp'].values.reshape((-1,1))
    ybars = np.abs(np.concatenate((ylow,yhigh),axis=1).T - y.T)
    plt.errorbar(x,y, yerr=ybars)
    plt.title(name_map[facility])
    plt.show()
    return ybars

facs = temp_fac_df['facility_id'].unique()
for fac in facs : 
    error_plot_facility(fac)

# COMMAND ----------

# MAGIC %md # By device
# MAGIC 
# MAGIC it looks like there are different zones

# COMMAND ----------

temp_device_fac = temp_agg_device.filter(col('facility_id').isin(big_facs)).toPandas()
temp_device_fac

# COMMAND ----------

def error_plot_device(facility) : 
    """
    plot 95% CI for temp readings by facility/device
    """
    plt.figure(figsize=(15,6))
    flt = (temp_device_fac['facility_id']==facility)
    subdf = temp_device_fac[flt]
    devices = subdf['label'].unique()
    for d in devices : 
        subdf2 = subdf[subdf['label']==d]
        x = subdf2['month'].values
        y = subdf2['pctl_50_temp'].values
        ylow = subdf2['pctl_2_5_temp'].values.reshape((-1,1))
        yhigh = subdf2['pctl_97_5_temp'].values.reshape((-1,1))
        ybars = np.abs(np.concatenate((ylow,yhigh),axis=1).T - y.T)
        plt.errorbar(x,y, yerr=ybars,alpha=0.6)
    plt.title(name_map[facility])
    #plt.legend(devices) #nooooo
    plt.show()
    return ybars
for fac in facs : 
    error_plot_device(fac)
