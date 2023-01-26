# Databricks notebook source
# MAGIC %md # Setup
# MAGIC - Create the output table if it does not exist.
# MAGIC - Get the max timestamp of upstream data for incremental load.
# MAGIC - Set run mode based on "Run Mode" widget.

# COMMAND ----------

# MAGIC %run ./lineage-config

# COMMAND ----------

output_tbl = "parsyl.prod_bronze.lineage_item_temperatures"
spark.conf.set('parsyl.output_tbl', output_tbl) # Allow access from SQL cells

# COMMAND ----------

# MAGIC %sql
# MAGIC create table if not exists ${parsyl.output_tbl} (
# MAGIC   item_id string,
# MAGIC   quantile_15_9 float,
# MAGIC   quantile_50 float,
# MAGIC   quantile_84_1 float,
# MAGIC   temp_category string,
# MAGIC   quantity double,
# MAGIC   source_updated_at timestamp,
# MAGIC   created_at timestamp
# MAGIC );

# COMMAND ----------

max_ts = spark.sql(f"select coalesce(max(source_updated_at)::string, 0::timestamp::string) from {output_tbl}").head()[0]
spark.conf.set('parsyl.max_ts', max_ts)

# COMMAND ----------

dbutils.widgets.dropdown('Run Mode', 'Incremental', ['Incremental', 'Full Refresh', 'Debug'])
run_mode = load_utils.parse_run_mode(dbutils.widgets.get('Run Mode'))

debug = run_mode == RunMode.DEBUG
# Note that we are using > because it is highly unlikely that there will be records in the new batch that have an
# identical timestamp to ones in the previous batch.
source_condition = f'inbound.ADS_LAST_UPDATED_DATETIME_UTC > \'{max_ts}\'' if run_mode == RunMode.INCREMENTAL else 'true'
spark.conf.set('parsyl.source_condition', source_condition)

# COMMAND ----------

# MAGIC %md # Commodity Temps
# MAGIC Create a table grouped by commodity with the average temp and standard deviation of each commodity. Also assign temperature bands here rather than on individual shipments. Will allow for understanding of excursions in individual shipments.

# COMMAND ----------

# MAGIC %sql
# MAGIC with inventory as (
# MAGIC   select
# MAGIC     item.item_id,
# MAGIC     cast(quantity as float) as quantity,
# MAGIC     case
# MAGIC       when inbound.average_temperature = '' then null
# MAGIC       else cast(inbound.average_temperature as float)
# MAGIC     end as average_temperature,
# MAGIC     case
# MAGIC       when inbound.front_temperature = '' then null
# MAGIC       else cast(inbound.front_temperature as float)
# MAGIC     end as front_temperature,
# MAGIC     case
# MAGIC       when inbound.middle_temperature = '' then null
# MAGIC       else cast(inbound.middle_temperature as float)
# MAGIC     end as middle_temperature,
# MAGIC     case
# MAGIC       when inbound.back_temperature = '' then null
# MAGIC       else cast(inbound.back_temperature as float)
# MAGIC     end as back_temperature,
# MAGIC     inbound.ADS_LAST_UPDATED_DATETIME_UTC as source_updated_at
# MAGIC   from
# MAGIC     parsyl.prod_bronze.lineage_inbound_order_details as inbound
# MAGIC     inner join parsyl.prod_bronze.lineage_item as item
# MAGIC       on inbound.item_id = item.item_id
# MAGIC   where
# MAGIC     ${parsyl.source_condition}
# MAGIC ),
# MAGIC temp_fill as (
# MAGIC   select
# MAGIC     *,
# MAGIC     case
# MAGIC       when front_temperature is not null then 1
# MAGIC       else 0
# MAGIC     end as front_fill,
# MAGIC     case
# MAGIC       when middle_temperature is not null then 1
# MAGIC       else 0
# MAGIC     end as middle_fill,
# MAGIC     case
# MAGIC       when back_temperature is not null then 1
# MAGIC       else 0
# MAGIC     end as back_fill,
# MAGIC     case when average_temperature is not null then 1
# MAGIC       else 0
# MAGIC     end as avg_fill,
# MAGIC     coalesce(front_temperature, 0) as front_temp,
# MAGIC     coalesce(middle_temperature, 0) as middle_temp,
# MAGIC     coalesce(back_temperature, 0) as back_temp,
# MAGIC     coalesce(average_temperature, 0) as avg_temp
# MAGIC   from inventory
# MAGIC ),
# MAGIC -- calculate averages
# MAGIC temp_averages as (
# MAGIC   select
# MAGIC     *,
# MAGIC     (front_temp + back_temp + middle_temp) / (front_fill + middle_fill + back_fill) as `front_middle_back`,
# MAGIC     (front_temp + back_temp + avg_temp) / (front_fill + middle_fill + avg_fill) as `front_back_avg`,
# MAGIC     (front_temp + avg_temp + middle_temp) / (front_fill + avg_fill + back_fill) as `front_middle_avg`,
# MAGIC     (avg_temp +	back_temp +	middle_temp) / (avg_fill + middle_fill + back_fill) as `avg_middle_back`
# MAGIC   from temp_fill
# MAGIC ),
# MAGIC -- remove excessively high averages. Set excesses to 0 to prep for calculating the final average. Update fill counts.
# MAGIC -- Removing outliers would be better but I think this will be ok because we are only removing some and then reporting a final average.
# MAGIC temp_corrected as (
# MAGIC   select
# MAGIC     item_id,
# MAGIC     quantity,
# MAGIC     source_updated_at,
# MAGIC     case when abs(average_temperature) > 3*abs(front_middle_back)
# MAGIC           or abs(average_temperature)>200
# MAGIC       then 0
# MAGIC       else avg_temp end as avg_temp,
# MAGIC     case when abs(average_temperature) > 3*abs(front_middle_back)
# MAGIC         or abs(average_temperature)>200
# MAGIC       then 0
# MAGIC       else avg_fill end as avg_fill,
# MAGIC     case when abs(middle_temperature) > 3*abs(front_back_avg)
# MAGIC         or abs(middle_temperature)>200
# MAGIC       then 0
# MAGIC       else middle_temp end as middle_temp,
# MAGIC     case when abs(middle_temperature) > 3*abs(front_back_avg)
# MAGIC         or abs(middle_temperature)>200
# MAGIC       then 0
# MAGIC       else middle_fill end as middle_fill,
# MAGIC     case when abs(back_temperature) > 3*abs(front_middle_avg)
# MAGIC         or abs(back_temperature)>200
# MAGIC       then 0
# MAGIC       else back_temp end as back_temp,
# MAGIC     case when abs(back_temperature) > 3*abs(front_middle_avg)
# MAGIC         or abs(back_temperature)>200
# MAGIC       then 0
# MAGIC       else back_fill end as back_fill,
# MAGIC     case when abs(front_temperature) > 3*abs(avg_middle_back)
# MAGIC         or abs(front_temperature)>200
# MAGIC       then 0
# MAGIC       else front_temp end as front_temp,
# MAGIC     case when abs(front_temperature) > 3*abs(avg_middle_back)
# MAGIC         or abs(front_temperature)>200
# MAGIC       then 0
# MAGIC       else front_fill end as front_fill
# MAGIC   from temp_averages
# MAGIC ),
# MAGIC -- calc the final average
# MAGIC final_temp as (
# MAGIC   select
# MAGIC     *,
# MAGIC     (front_temp + back_temp + middle_temp + avg_temp) / (front_fill + middle_fill + back_fill + avg_fill) as `avg_temperature`
# MAGIC   from temp_corrected
# MAGIC )
# MAGIC 
# MAGIC select
# MAGIC   item_id,
# MAGIC   quantity,
# MAGIC   avg_temperature,
# MAGIC   source_updated_at
# MAGIC from
# MAGIC   final_temp
# MAGIC where
# MAGIC   avg_temperature is not null

# COMMAND ----------

inventory = _sqldf

# COMMAND ----------

if debug:
    inventory.display()

# COMMAND ----------

if debug:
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
                   f.sum("quantity").alias("quantity"),
                   f.max(col("source_updated_at")).alias("source_updated_at")
                   )
              .withColumn("quantiles", quantile_spark(col("temps"),  col("weights")))
              .withColumn("quantile_15_9", col("quantiles").getItem("quantile_0.159"))
              .withColumn("quantile_50", col("quantiles").getItem("quantile_0.5"))
              .withColumn("quantile_84_1", col("quantiles").getItem("quantile_0.841"))
              )

# COMMAND ----------

if debug:
    inv_agg.display()

# COMMAND ----------

if debug:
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
            .withColumn('created_at', f.current_timestamp())
            .select("item_id", "quantile_15_9", "quantile_50", "quantile_84_1", "temp_category", "quantity", "source_updated_at", "created_at")).cache()

# COMMAND ----------

if debug:
    temps.display()

# COMMAND ----------

# MAGIC %md ## Create/Update table

# COMMAND ----------

load_utils.perform_load(temps, output_tbl, "item_id", run_mode)
