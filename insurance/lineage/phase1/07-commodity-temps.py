# Databricks notebook source
# MAGIC %md # Commodity Temps
# MAGIC Create a table grouped by commodity with the average temp and standard deviation of each commodity. Also assign temperature bands here rather than on individual shipments. Will allow for understanding of excursions in individual shipments.

# COMMAND ----------

# MAGIC %run ./lineage-config

# COMMAND ----------

inventory = spark.sql("""with inventory as (select
      item.item_id,
      cast(quantity as float) as quantity, 
      case when inbound.average_temperature = '' then null else cast(inbound.average_temperature as float) end as average_temperature,
      case when inbound.front_temperature = '' then null else cast(inbound.front_temperature as float) end as front_temperature,
      case when inbound.middle_temperature = '' then null else cast(inbound.middle_temperature as float) end as middle_temperature,
      case when inbound.back_temperature = '' then null else cast(inbound.back_temperature as float) end as back_temperature
      from
        prod_bronze.lineage_inbound_order_details as inbound
        inner join prod_bronze.lineage_item as item
            on inbound.item_id = item.item_id                                  
),
temp_fill as (select
      *,
      case when front_temperature is not null then 1 else 0 end as front_fill,
      case when middle_temperature is not null then 1 else 0 end as middle_fill,
      case when back_temperature is not null then 1 else 0 end as back_fill,
      case when average_temperature is not null then 1 else 0 end as avg_fill,
      coalesce(front_temperature,0) as front_temp,
      coalesce(middle_temperature,0) as middle_temp,
      coalesce(back_temperature,0) as back_temp,
      coalesce(average_temperature,0) as avg_temp
      from inventory
),
-- calculate averages
temp_averages as (select
    *,
    (front_temp +	back_temp +	middle_temp) / (front_fill+middle_fill+back_fill) as `front_middle_back`,
    (front_temp +	back_temp +	avg_temp) / (front_fill+middle_fill+avg_fill) as `front_back_avg`,
    (front_temp +	avg_temp +	middle_temp) / (front_fill+avg_fill+back_fill) as `front_middle_avg`,
    (avg_temp +	back_temp +	middle_temp) / (avg_fill+middle_fill+back_fill) as `avg_middle_back`
  from temp_fill
),
-- remove excessively high averages. Set excesses to 0 to prep for calculating the final average. Update fill counts.
-- Removing outliers would be better but I think this will be ok because we are only removing some and then reporting a final average.
temp_corrected as (select
  item_id,
  quantity,
  case when abs(average_temperature) > 3*abs(front_middle_back)
        or abs(average_temperature)>200
    then 0
    else avg_temp end as avg_temp,
  case when abs(average_temperature) > 3*abs(front_middle_back)
      or abs(average_temperature)>200
    then 0
    else avg_fill end as avg_fill,
  case when abs(middle_temperature) > 3*abs(front_back_avg)
      or abs(middle_temperature)>200
    then 0
    else middle_temp end as middle_temp,
  case when abs(middle_temperature) > 3*abs(front_back_avg)
      or abs(middle_temperature)>200
    then 0
    else middle_fill end as middle_fill,
  case when abs(back_temperature) > 3*abs(front_middle_avg)
      or abs(back_temperature)>200
    then 0
    else back_temp end as back_temp,
  case when abs(back_temperature) > 3*abs(front_middle_avg)
      or abs(back_temperature)>200
    then 0
    else back_fill end as back_fill,
  case when abs(front_temperature) > 3*abs(avg_middle_back)
      or abs(front_temperature)>200
    then 0
    else front_temp end as front_temp,
  case when abs(front_temperature) > 3*abs(avg_middle_back)
      or abs(front_temperature)>200
    then 0
    else front_fill end as front_fill
  from temp_averages
),
-- calc the final average
final_temp as (select
  temp_corrected.*,
  (front_temp +	back_temp +	middle_temp + avg_temp) / (front_fill+middle_fill+back_fill+avg_fill) as `avg_temperature`
  from temp_corrected
)
select item_id, quantity, avg_temperature from 
final_temp where avg_temperature is not null""")

# COMMAND ----------

inventory.display()

# COMMAND ----------

inventory.dtypes

# COMMAND ----------

# MAGIC %md ## Weighted percentiles

# COMMAND ----------

def weighted_quantile(values, sample_weight, 
                      values_sorted=False, old_style=False):
    """ Very close to numpy.percentile, but supports weights.
    NOTE: quantiles should be in [0, 1]!
    :param values: numpy.array with data
    :param quantiles: array-like with many quantiles needed
    :param sample_weight: array-like of the same length as `array`
    :param values_sorted: bool, if True, then will avoid sorting of
        initial array
    :param old_style: if True, will correct output to be consistent
        with numpy.percentile.
    :return: numpy.array with computed quantiles.
    """
    values = np.array(values)
    quantiles = np.array([0.159,.5,.841])
    sample_weight = np.array(sample_weight)
    
    if values.shape[0] == 0 or sample_weight.shape[0] == 0:
        return [None] * 3
    
    assert np.all(quantiles >= 0) and np.all(quantiles <= 1), \
        'quantiles should be in [0, 1]'

    if not values_sorted:
        sorter = np.argsort(values)
        values = values[sorter]
        sample_weight = sample_weight[sorter]

    weighted_quantiles = np.cumsum(sample_weight) - 0.5 * sample_weight
    if old_style:
        # To be convenient with numpy.percentile
        weighted_quantiles -= weighted_quantiles[0]
        weighted_quantiles /= weighted_quantiles[-1]
    else:
        weighted_quantiles /= np.sum(sample_weight)
    return np.interp(quantiles, weighted_quantiles, values).tolist()

schema = StructType([
    StructField("quantile_0.159", FloatType()),
    StructField("quantile_0.5", FloatType()),
    StructField("quantile_0.841", FloatType())
])

quantile_spark = udf(weighted_quantile, schema)

# COMMAND ----------

inv_agg = (inventory
              .groupby("item_id")
              .agg(
                   f.collect_list(col("avg_temperature")).alias("temps"),
                   f.collect_list(col("quantity")).alias("weights"),
                   f.sum("quantity").alias("quantity")
                   )
              .withColumn("quantiles", quantile_spark(col("temps"),  col("weights")))
              .withColumn("quantile_15_9", col("quantiles").getItem("quantile_0.159"))
              .withColumn("quantile_50", col("quantiles").getItem("quantile_0.5"))
              .withColumn("quantile_84_1", col("quantiles").getItem("quantile_0.841"))
              )

# COMMAND ----------

inv_agg.display()

# COMMAND ----------

inv_agg.count()

# COMMAND ----------

# MAGIC %md ## Temp bands

# COMMAND ----------

temps = (inv_agg
            .withColumn('temp_category',
                    f.when(col('quantile_50') < lit(0), lit('ultra cold'))
                    .when(col('quantile_50') < lit(32), lit('frozen'))
                    .when(col('quantile_50') < lit(41), lit('fresh'))
                    .when(col('quantile_50') >= lit(41), lit('not refrigerated'))
                    .otherwise(lit('no_temp')))
            .select("item_id", "quantile_15_9", "quantile_50", "quantile_84_1", "temp_category", "quantity")).cache()

# COMMAND ----------

temps.display()

# COMMAND ----------

# MAGIC %md ## Create table

# COMMAND ----------

overwrite = True
if overwrite : 
    tbl_name = "prod_bronze.lineage_item_temperatures"
    (temps
     .write
     .format('delta')
     .mode('overwrite')
     .option("overwriteSchema", "true")
     .option('header','true')
     .saveAsTable(tbl_name)
    )
    print(f"saved {tbl_name}")

# COMMAND ----------


