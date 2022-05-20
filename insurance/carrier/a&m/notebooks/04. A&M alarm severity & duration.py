# Databricks notebook source
# MAGIC %run "./A&M Config"

# COMMAND ----------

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

mech_fail_alarms = [
        4,6,7,11,12,13,14,15,16,17,18,20,
        30,31,32,35,39,41,51,56,71,72,
        74,75,76,77,96,100,101,102,204,255,
        2003,2004,2005,2006,3000,3002,5005,
        5006,5008,5009,5010,5024,5025,5026,
        5027,5028,5030,5031,5032,5033,5034,
        6000,6002,21100,22100,22103,22400,
        22403,22500,22503,22800,22803,23100,
        23101,23800,23803,24100,24103,24200,
        24203,24300,24303,24400,24403,25100,
        25200,25300,25400,25500,25503,25600,
        25603,25800,25803,26100,26105,26106,
        26109,26110,26217,26218,26300,26500,
        27100,29000,29001,29002,29006
    ]
severe_mech_fail_alarms = [
    4,6,15,16,20,30,31,35,51,71,72,100,
    101,102,204,2003,2004,2005,2006,3000,
    3002,5006,5008,5009,5010,5024,5025,
    5026,5027,5028,5030,5031,5032,5033,
    5034,6000,21100,22100,22103,22400,
    22403,22500,22503,22800,22803,23100,
    23101,23800,23803,24100,24103,24200,
    24203,24300,24303,24400,24403,25100,
    25200,25300,25400,25500,25503,25600,
    25603,25800,25803,26100,26105,26106,
    26109,26110,26217,26218,26300,26500,
    27100,29000,29001,29002,29006
]

temp_alarms = [53,62,63]

mech_fail_alarms_array = f.array([lit(x) for x in mech_fail_alarms])
severe_mech_fail_alarms_aray = f.array([lit(x) for x in severe_mech_fail_alarms])
temp_alarms_array = f.array([lit(x) for x in temp_alarms])
#master_split_spark.filter(col('seg_id')=='175334R_st_5').select('EventDateTimeUTC','AmbientTemp','SetpointTemp1','ReturnAirTemp1','SupplyAirTemp1','AlarmCode0','AlarmCode1').display()

logical_or = lambda u, v : (u) | (v) 
alarm_code_fields = ['AlarmCode' + repr(i) for i in range(8)]

from functools import reduce

is_alarm_ = lambda alarm_code, poss_alarms : True if alarm_code in poss_alarms else False
is_alarm_udf = udf(is_alarm_, BooleanType())
def any_alarm_(alarm_cols, poss_alarms) : 
    log_cols = [is_alarm_udf(col(c), poss_alarms) for c in alarm_cols]
    reduction = reduce(logical_or, log_cols)
    return reduction

any_alarm = lambda l : any_alarm_(alarm_code_fields, l)

master_split_spark_alarms = (master_split_spark
                             .withColumn('AlarmCodeMech', any_alarm(mech_fail_alarms_array).cast(IntegerType()))
                             .withColumn('AlarmCodeMechSevere', any_alarm(severe_mech_fail_alarms_aray).cast(IntegerType()))
                             .withColumn('AlarmCodeTemp', any_alarm(temp_alarms_array).cast(IntegerType()))
                             .withColumn('MechTempAlarm',
                                         f.when((col('AlarmCodeMech') == 1) & (col('AlarmCodeTemp') == 1), lit(1)).otherwise(lit(0))
                                        )
                             .withColumn('NonMechTempAlarm', 
                                         f.when((col('AlarmCodeMech') == 0) & (col('AlarmCodeTemp') == 1), lit(1)).otherwise(lit(0))
                                        )
                             .withColumn('SevereMechTempAlarm', 
                                         f.when((col('AlarmCodeMechSevere') == 1) & (col('AlarmCodeTemp') == 1), lit(1)).otherwise(lit(0))
                                        )
                             .withColumn('FrozenFlag', f.when(col('SetPointTemp1') < 0., lit(1)).otherwise(lit(0)))
                            )



# COMMAND ----------

from pyspark.sql.window import Window

def split_alarms(alarm_field, df) : 
    w0 = Window().partitionBy('seg_id',).orderBy(alarm_field)
    w1 = Window().partitionBy('seg_id',).orderBy('EventDateTimeUTC')
    
    columns_in = [*df.columns]
    suffixes = ['_status_group','_excursion_group']
    extra_columns = [alarm_field + x for x in suffixes]
    df_transform = (
        df
        .sort('seg_id','EventDateTimeUTC')
        .withColumn('alarm_group', f.dense_rank().over(w0))
        .withColumn('new_status', f.when(col('alarm_group') != f.lag(col('alarm_group')).over(w1), lit(1)).otherwise(lit(0)))
        .withColumn(extra_columns[0], f.sum('new_status').over(w1))
        .withColumn(extra_columns[1], f.concat(col('seg_id'),
                                               lit('_'+alarm_field+'_'), 
                                               f.when(col(alarm_field)==1,lit('alarm_')).otherwise(lit('notalarm_')), 
                                               col(extra_columns[0])))
    )
    
    df_out = df_transform.select(columns_in + extra_columns)
    return df_out
master_split_spark_alarms_excurs = split_alarms('AlarmCodeTemp', master_split_spark_alarms)
master_split_spark_alarms_excurs = split_alarms('MechTempAlarm', master_split_spark_alarms_excurs)
master_split_spark_alarms_excurs = split_alarms('SevereMechTempAlarm', master_split_spark_alarms_excurs)

# COMMAND ----------

# this takes some time to persist all those window functions
(
    master_split_spark_alarms_excurs
    .write
    .option('header','true')
    .mode('overwrite')
    .format('parquet')
    .save(base_dbfs_path + '/carrier_ts_with_excusion_grouping')
)
