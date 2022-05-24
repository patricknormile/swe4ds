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
power_control_mode_val = ['Maintenance','Remote'] #to cut off alarm - if this appears is it over?
alarm_lead = [4,6,7,11,12,13,14,17,18,75,76,77,6000,6002,101,102] # has to happen (at least one)
cannot_lead = [1,2,3,19,41] # cannot have any one of these
shutdown = [30,31] # has to occur (at least one)
temp_alarms = [53,62,63] # has to occur (at least one)

turn_array = lambda y : f.array([lit(x) for x in y])

power_ctrl_mode_array = turn_array(power_control_mode_val)
alarm_lead_array = turn_array(alarm_lead)
cannot_lead_array = turn_array(cannot_lead)
shutdown_array = turn_array(shutdown)
temp_alarms_array = f.array([lit(x) for x in temp_alarms])
#master_split_spark.filter(col('seg_id')=='175334R_st_5').select('EventDateTimeUTC','AmbientTemp','SetpointTemp1','ReturnAirTemp1','SupplyAirTemp1','AlarmCode0','AlarmCode1').display()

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

master_split_spark_alarms = (master_split_spark
                             .withColumn('PowerCtrlMaint', any_alarm_(['PowerControlMode'], power_ctrl_mode_array).cast(IntegerType()))
                             .withColumn('AlarmCodeLead', any_alarm(alarm_lead_array).cast(IntegerType()))
                             .withColumn('AlarmCodeCannotLead', any_alarm(cannot_lead_array).cast(IntegerType()))
                             .withColumn('AlarmCodeShutdown', any_alarm(shutdown_array).cast(IntegerType()))
                             .withColumn('AlarmCodeTemp', any_alarm(temp_alarms_array).cast(IntegerType()))
#                             .withColumn('MechTempAlarm',
#                                         f.when((col('AlarmCodeMech') == 1) & (col('AlarmCodeTemp') == 1), lit(1)).otherwise(lit(0))
#                                        )
#                             .withColumn('NonMechTempAlarm', 
#                                         f.when((col('AlarmCodeMech') == 0) & (col('AlarmCodeTemp') == 1), lit(1)).otherwise(lit(0))
#                                        )
#                             .withColumn('SevereMechTempAlarm', 
#                                         f.when((col('AlarmCodeMechSevere') == 1) & (col('AlarmCodeTemp') == 1), lit(1)).otherwise(lit(0))
#                                        )
                             .withColumn('FrozenFlag', f.when(col('SetPointTemp1') < 0., lit(1)).otherwise(lit(0)))
                            )



# COMMAND ----------

def add_field_cummulative(df, ind_field, func = f.max) : 
    w = Window().partitionBy('seg_id').orderBy('EventDateTimeUTC')
    df_new = (df
              .withColumn(ind_field+"_uptoNow", func(ind_field).over(w))
             )
    return df_new

df_intermediate = master_split_spark_alarms
for x in ['AlarmCodeLead','AlarmCodeCannotLead','AlarmCodeShutdown','AlarmCodeTemp','PowerCtrlMaint'] :
    df_intermediate = add_field_cummulative(df_intermediate,x)

def heat_alarm_determination(df, ) : 
    cond_0 = (col('AlarmCodeCannotLead_uptoNow') == 1)
    cond_1 = (col('AlarmCodeLead_uptoNow') == 1)
    cond_2 = (col('AlarmCodeShutdown') == 1)
    cond_3 = (col('PowerCtrlMaint_uptoNow') == 1)
    cond_mech_and_shutdown = ((cond_1 & cond_2) & (~cond_0))
    cond_mech_and_shutdown_and_heat = (cond_mech_and_shutdown & (col('AlarmCodeTemp') == 1))    
    cond_mech_and_shutdown_and_heat_curshut = (cond_mech_and_shutdown_and_heat & (col('AlarmCodeShutdown') == 1))
    end_with_maint = (cond_mech_and_shutdown_and_heat_curshut & (~cond_3)) 
    #df_agg = df
    df_new = (df
              .withColumn('MechTempAlarm', f.when(end_with_maint, lit(1)).otherwise(lit(0)))
              .withColumn('MechTempDuration_hours', f.when(end_with_maint, col('lag') / (60**2)).otherwise(lit(0.)))
             )
    return df_new

df_intermediate = heat_alarm_determination(df_intermediate)

# COMMAND ----------

# this takes some time to persist all those window functions
(
    df_intermediate
    .write
    .option('header','true')
    .mode('overwrite')
    .format('parquet')
    .save(base_dbfs_path + '/carrier_ts_with_new_mechheat_alarm')
)

# COMMAND ----------

# MAGIC %md #Aggregations

# COMMAND ----------

ts_path = base_dbfs_path + '/carrier_ts_with_new_mechheat_alarm'
df_ts = spark.read.parquet(ts_path).sort(['seg_id','EventDateTimeUTC']).filter((col('Latitude') > 1) & (col('Longitude') < -1))

aggdict = {
    'EventDateTimeUTC' : [[f.min, f.max], ['min_','max_']]
    ,'TRUModelNumber' : [[f.first], ['']]
    ,'TruSerialNumber' : [[f.first], ['']]
    ,'DeviceID' : [[f.first], ['']]
    ,'AssetName' : [[f.first],['']]
    ,'ControlMode' : [[f.first],['']]
    ,'SwitchOnHours' : [[f.min,f.max], ['start_','end_']]
    ,'EngineRunHours' : [[f.min,f.max], ['start_','end_']]
    ,'StandbyHours' : [[f.min,f.max], ['start_','end_']]
    ,'SetpointTemp1' : [[f.first], ['']]
    ,'AmbientTemp' : [[f.mean, f.min, f.max], ['avg_','min_','max_']]
    ,'ReturnAirTemp1' : [[f.mean,f.min,f.max], ['avg_','min_','max_']]
    ,'SupplyAirTemp1' : [[f.mean, f.min, f.max], ['avg_','min_','max_']]
    ,'FuelLevel' : [[f.mean, f.min, f.max], ['avg_','min_','max_']]
    ,'Latitude' : [[f.first, f.last], ['first_','last_']]
    ,'Longitude' : [[f.first, f.last], ['first_','last_']]
    ,'AlarmCode0' : [[f.collect_set], ['']]
    ,'AlarmCode1' : [[f.collect_set], ['']]
    ,'AlarmCode2' : [[f.collect_set], ['']]
    ,'AlarmCode3' : [[f.collect_set], ['']]
    ,'AlarmCode4' : [[f.collect_set], ['']]
    ,'AlarmCode5' : [[f.collect_set], ['']]
    ,'AlarmCode6' : [[f.collect_set], ['']]
    ,'AlarmCode7' : [[f.collect_set], ['']]
    ,'FrozenFlag' : [[f.first], ['']]
    ,'ReadID' : [[f.count], ['count_']]
    ,'MechTempAlarm' : [[f.max], ['']]
    ,'MechTempDuration_hours' : [[f.sum, f.mean], ['total_','avg_']]
}

def check_aggdict(aggdict) : 
    """
    check if aggdict has right shape
    doesn't check if types are correct
    """
    
    n = len(aggdict)
    logic_array = np.array([False] * n)
    for i, k in enumerate(aggdict) :
        test0, test1 = False, False
        v = aggdict[k]
        if len(v) == 2 : 
            test0 = True
            if len(v[0]) == len(v[1]) :
                test1 = True
        logic_array[i] = test0 and test1
        
    return logic_array.all()

def spark_agg_df(df, groupby, aggdict) : 
    
    """
    Aggregate a df based on aggdict
    """
    
    assert check_aggdict(aggdict), 'Aggregation dictionary not right'
    
    aggdf = (df
             .groupBy(groupby)
             .agg(
                 *(v[0][i](k).alias(v[1][i] + k) for k,v in aggdict.items() for i in range(len(v[0])))
             )
            )
    
    return aggdf

master_split_agg = spark_agg_df(df_ts, ['seg_id','seg_type'], aggdict)

# COMMAND ----------

master_split_agg.count()

# COMMAND ----------

# MAGIC %md #Finalize Agged Table

# COMMAND ----------

master_split_agg = (master_split_agg
                    .withColumn('all_alarms', reduce(f.array_union, alarm_code_fields))
                    .withColumn('length_hours', 
                                (f.unix_timestamp('max_EventDateTimeUTC') - f.unix_timestamp('min_EventDateTimeUTC')) / 3600.
                               )
                    .withColumn('LeadMechAlarm', 
                                f.when(f.size(f.array_intersect(col('all_alarms'),alarm_lead_array)) > 0, lit(1)).otherwise(lit(0))
                                #any_alarm_(['all_alarms'],alarm_lead_array).cast(IntegerType())
                               )
                    .withColumn('NotLeadMechAlarm', 
                                f.when(f.size(f.array_intersect(col('all_alarms'),cannot_lead_array)) > 0, lit(1)).otherwise(lit(0))
                                #any_alarm_(['all_alarms'],cannot_lead_array).cast(IntegerType())
                               )
                    .withColumn('ShutDownAlarm', 
                                f.when(f.size(f.array_intersect(col('all_alarms'),shutdown_array)) > 0, lit(1)).otherwise(lit(0))
                                #any_alarm_(['all_alarms'],shutdown_array).cast(IntegerType())
                               )
                    .withColumn('TempAlarm', 
                                f.when(f.size(f.array_intersect(col('all_alarms'),temp_alarms_array)) > 0, lit(1)).otherwise(lit(0))
                                #any_alarm_(['all_alarms'], temp_alarms_array).cast(IntegerType())
                               )
                   )
ms_columns = master_split_agg.columns
master_split_agg = master_split_agg.select([x for x in ms_columns if x not in alarm_code_fields])

# COMMAND ----------

(master_split_agg
 .write
 .format('parquet')
 .option('header','true')
 .mode('overwrite')
 .save('dbfs:/FileStore/shared_uploads/pnormile@parsyl.com/carrier_agged_parquet_updt_may23')
)
