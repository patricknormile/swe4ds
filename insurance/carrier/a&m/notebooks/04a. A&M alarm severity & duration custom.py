# Databricks notebook source
# MAGIC %run "./A&M Config"

# COMMAND ----------

model_df = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/model_info.p').reset_index()
model_df_spark = spark.createDataFrame(model_df).select('index','model')

ts_path = 'dbfs:/FileStore/shared_uploads/pnormile@parsyl.com/carrier_sh_st_split_parquet_updt'
alarm_cols = ['AlarmCode0','AlarmCode1','AlarmCode2','AlarmCode3','AlarmCode4','AlarmCode5','AlarmCode6','AlarmCode7']

master_split_spark = (
    spark
    .read
    .parquet(ts_path)
)
for ac in alarm_cols : 
    master_split_spark = master_split_spark.withColumn(ac, col(ac).cast(IntegerType()))
    
master_split_spark = (master_split_spark
                      .sort(['seg_id','EventDateTimeUTC'])
                      .filter((col('Latitude') > 1) & (col('Longitude') < -1))
                     )

master_split_spark = master_split_spark.join(model_df_spark, master_split_spark['TRUModelNumber'] == model_df_spark['index'], 'left')

mech_new_codes = [41,31]
mech_new_array = f.array([lit(x) for x in mech_new_codes])
mech_list_array = [f.array([lit(x)]) for x in mech_new_codes]

temp_alarms = [53,62,63]
temp_alarms_array = f.array([lit(x) for x in temp_alarms])

logical_or = lambda u, v : (u) | (v) 
logical_and = lambda u, v : (u) & (v)
alarm_code_fields = ['AlarmCode' + repr(i) for i in range(8)]

from functools import reduce

is_alarm_ = lambda alarm_code, poss_alarms : True if alarm_code in poss_alarms else False
is_alarm_udf = udf(is_alarm_, BooleanType())

def any_alarm_(alarm_cols, poss_alarms) : 
    log_cols = [is_alarm_udf(col(c), poss_alarms) for c in alarm_cols]
    reduction = reduce(logical_or, log_cols)
    return reduction

any_alarm = lambda l : any_alarm_(alarm_code_fields, l)

def all_alarm(bigL) : 
    log_list = [any_alarm(l) for l in bigL]
    reduction = reduce(logical_and, log_list)
    return reduction

spark_df = (master_split_spark
            .withColumn('Alarm_41', all_alarm([mech_list_array[0]]).cast(IntegerType()))
            .withColumn('Alarm_31', all_alarm([mech_list_array[1]]).cast(IntegerType()))
            .withColumn('AlarmCodeMech', all_alarm(mech_list_array).cast(IntegerType()))
            .withColumn('AlarmCodeTemp', any_alarm(temp_alarms_array).cast(IntegerType()))
            .withColumn('MechTempAlarm', 
                        f.when((col('AlarmCodeMech') == 1) & (col('AlarmCodeTemp') == 1), lit(1)).otherwise(lit(0))
                       )
           )

# COMMAND ----------

spark_df.display()

# COMMAND ----------

spark_df.agg(f.sum('Alarm_41'),f.sum('Alarm_31'),f.sum('AlarmCodeMech'), f.sum('MechTempAlarm')).show()

# COMMAND ----------

# MAGIC %md # Ordered list

# COMMAND ----------

from pyspark.sql.window import Window
def df_ordered_events(split_spark, sequence_mech, heat_alarms) : 
    """
    DR - dense rank field
    NC - new change field
    SG - status group field
    """
    windowsMech = {mechField : Window().partitionBy('seg_id').orderBy(mechField) for mechField in sequence_mech}
    w1 = Window().partitionBy('seg_id').orderBy('EventDateTimeUTC')

    spark_df = (split_spark
                .sort(['seg_id','EventDateTimeUTC'])
               )
               
    #segments = split_spark.select('seg_id').dropDuplicates()
    #event_mins = [split_spark.filter(col(mechField)==1).groupBy('seg_id').agg(f.min('EventDateTimeUTC').alias(mechField + '_min')) 
    # for mechField in sequence_mech]
    
    for mechField in sequence_mech : 
        dr_field = f"{mechField}_DR"
        nc_field = f"{mechField}_NC"
        sg_field = f"{mechField}_SG"
        spark_df = (spark_df
                    #.withColumn(dr_field, f.dense_rank().over(windowsMech[mechField]))
                    #.withColumn(nc_field, f.when(col(dr_field) != f.lag(col(dr_field)).over(w1), lit(1)).otherwise(lit(0)))
                    .withColumn(sg_field, f.sum(mechField).over(w1))
                   )
    
    spark_df = spark_df.withColumn(sequence_mech[0]+'_VALID', f.when(col(sequence_mech[0]+'_SG') > 0, lit(1)).otherwise(lit(0)))
    #if len > 1? assert len > 1
    for i, mechField in enumerate(sequence_mech[1:], 1) : 
        prevMech = sequence_mech[i-1]
        prev_sg_field = f"{prevMech}_SG"
        sg_field = f"{mechField}_SG"
        prev_valid = f"{prevMech}_VALID"
        valid_field = f"{mechField}_VALID"
        spark_df = (spark_df
                    .withColumn(valid_field, 
                                f.when(
                                    (f.lag(sg_field).over(w1) != col(sg_field)) & (col(prev_valid) == 1), 
                                    lit(1)
                                ).otherwise(lit(0))
                               )
                    .withColumn(valid_field, f.max(valid_field).over(w1))
                   )
        
        
    spark_df = (spark_df

                .withColumn('AlarmCodeMech', all_alarm(mech_list_array).cast(IntegerType()))
                .withColumn('AlarmCodeTemp', any_alarm(temp_alarms_array).cast(IntegerType()))
                .withColumn('MechTempAlarm', 
                            f.when((col('AlarmCodeMech') == 1) & (col('AlarmCodeTemp') == 1), lit(1)).otherwise(lit(0))
                           )
               )
    return spark_df

df_ordered_events(spark_df, ['Alarm_41','Alarm_31'],'h').display()

# COMMAND ----------

# MAGIC %md save df here before proceding because the window functions are slow

# COMMAND ----------

power_control_mode_val = ['Maintenance','Remote'] #to cut off alarm - if this appears is it over?
alarm_lead = [4,6,7,11,12,13,14,17,18,75,76,77,6000,6002,101,102] # has to happen (at least one)
cannot_lead = [1,2,3,19,41] # cannot have any one of these
shutdown = [30,31] # has to occur (at least one)
temp_alarms = [53,62,63] # has to occur (at least one)


