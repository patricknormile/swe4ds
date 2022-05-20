# Databricks notebook source
# MAGIC %run "./A&M Config"

# COMMAND ----------

from lifelines import KaplanMeierFitter 
model_df = pd.read_pickle('/dbfs/FileStore/shared_uploads/mmollerus@parsyl.com/model_info.p').reset_index()
model_df_spark = spark.createDataFrame(model_df).select('index','model')

# COMMAND ----------

tbl_path = base_dbfs_path + '/carrier_ts_with_excusion_grouping'

alarm_code_fields = ['AlarmCode' + repr(i) for i in range(8)]
logical_or = lambda u, v : (u) | (v) 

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

def set_alarms(alarm_col, alarm_codes) : 
    set_codes = set(alarm_codes)
    set_alarms = set(alarm_array) 
    intersect = set_codes.intersection(set_alarms)
    return intersect
set_alarms_udf = udf(set_alarms, ArrayType(IntegerType()))

def all_alarms(alarm_cols, alarm_codes) : 
    log_cols = [set_alarms_udf(col(c), alarm_codes) for c in alarm_cols]
    reduction = reduce(set.union, log_cols)
    return reduction
all_alarms_udf = udf(all_alarms, ArrayType(IntegerType()))

alarm_cols = [col(x) for x in alarm_code_fields]
spark_ts = spark.read.parquet(tbl_path).withColumn('all_alarms', f.array(alarm_cols))

spark_ts = spark_ts.join(model_df_spark, spark_ts['TRUModelNumber'] == model_df_spark['index'], 'left')


aggby_journey = (
    spark_ts
    .groupBy('AssetName','seg_id','model','MechTempAlarm_status_group','MechTempAlarm_excursion_group')
    .agg(
        f.count('AssetID').alias('row_count'),
        f.min('EventDateTimeUTC').alias('mintime'),
        f.max('EventDateTimeUTC').alias('maxtime'),
        f.max('SevereMechTempAlarm').alias('SevereMechTempAlarm'),
        *(f.collect_set(x).alias(x) for x in alarm_code_fields)
    )
    .withColumn('all_alarms', reduce(f.array_union, alarm_cols))
    .select('AssetName','seg_id','model','MechTempAlarm_status_group','MechTempAlarm_excursion_group','row_count','mintime','maxtime','SevereMechTempAlarm','all_alarms')
    .withColumn('mech_alarms', f.array_intersect(mech_fail_alarms_array, col('all_alarms')))
    .withColumn('heat_alarms', f.array_intersect(temp_alarms_array, col('all_alarms')))
    .withColumn('severemech_alarms', f.array_intersect(severe_mech_fail_alarms_aray, col('all_alarms')))
    .withColumn('duration', (f.unix_timestamp(col('maxtime')) - f.unix_timestamp(col('mintime'))))
    .withColumn('duration_hours', col('duration') / (60**2))
    .withColumn('has_alarm', f.when(col('MechTempAlarm_excursion_group').contains('notalarm'), lit(0)).otherwise(lit(1)))
    .withColumn('has_mech_alarm', f.when(f.size('mech_alarms') > 0, lit(1)).otherwise(lit(0)))
    .withColumn('has_severemech_alarm', f.when(f.size('severemech_alarms') > 0, lit(1)).otherwise(lit(0)))
    .withColumn('has_heat_alarm', f.when(f.size('heat_alarms') > 0, lit(1)).otherwise(lit(0)))
    .withColumn('no_mech_alarms', f.size('mech_alarms'))
    .withColumn('no_severemech_alarms', f.size('severemech_alarms'))
    .withColumn('no_heat_alarms', f.size('heat_alarms'))    
)

aggby_journey.display()


# COMMAND ----------

def aggby_journey_based_on_input(aggby_journey, mech_must_have = [41,31], heat_alarms = [53,62,63], duration = 0) : 
    """
    Create a new journey specific indicator 
    need to use journey for now since alarms carry over to not alarm time based on DF created in 04.
    """
    mech_array = f.array([lit(x) for x in mech_must_have])
    heat_array = f.array([lit(x) for x in heat_alarms])
    df = (aggby_journey
          .withColumn('real_alarm', 
                      f.when(
                          (col('has_alarm')==1) & \
                          (f.size(f.array_intersect(col('mech_alarms'),mech_array)) == f.size(mech_array)) & \
                          (col('duration_hours') >= duration)
                          ,
                             lit(1)
                            ).otherwise(lit(0))
                     )
         )
    return df
#aggby_journey_based_on_input(aggby_journey, mech_must_have = [41,31], heat_alarms = [53,62,63], duration = 0).agg(f.sum('has_alarm'),f.sum('real_alarm')).show()

def group_to_segments(aggby_journey, ) : 
    journey_pd = aggby_journey.toPandas()
    segment = journey_pd.groupby(['AssetName','seg_id'], as_index=False).agg(
        row_count = pd.NamedAgg('row_count','sum'),
        mintime = pd.NamedAgg('mintime','min'),
        maxtime = pd.NamedAgg('maxtime','max'),
        duration = pd.NamedAgg('duration','sum'),
        duration_hours = pd.NamedAgg('duration_hours','sum'),
        has_alarm = pd.NamedAgg('has_alarm','max'),
        has_mech_alarm	= pd.NamedAgg('has_mech_alarm','max'),
        has_severemech_alarm =pd.NamedAgg('has_severemech_alarm','max'),
        has_heat_alarm	=pd.NamedAgg('has_heat_alarm','max'),
        no_mech_alarms	=pd.NamedAgg('no_mech_alarms','sum'),#not quite
        no_severemech_alarms =pd.NamedAgg('no_severemech_alarms','sum'),
        no_heat_alarms = pd.NamedAgg('no_heat_alarms','sum'), 
        real_alarm = pd.NamedAgg('real_alarm', 'max')
    )
    return segment

def segment_to_survival(segment) : 
    surv_df = segment.copy()
    surv_df = surv_df.set_index(['AssetName','mintime']).sort_index()
    surv_df['fail'] = surv_df.groupby([pd.Grouper(level='AssetName')])['real_alarm'].cumsum()
    surv_df['exclude'] = np.where(surv_df.groupby(pd.Grouper(level='AssetName'))['fail'].shift(1) > 0, 1, 0)
    surv_df['mintime'] = surv_df.index.get_level_values(1)
    surv_df = surv_df.droplevel(1)
    surv_df = surv_df[surv_df['exclude']==0]
    survival_df = surv_df.groupby(pd.Grouper(level='AssetName')).\
        agg(mintime = pd.NamedAgg(column='mintime', aggfunc='min'),
            maxtime = pd.NamedAgg(column='maxtime', aggfunc='max'),
            duration = pd.NamedAgg('duration','sum'),
            duration_hours = pd.NamedAgg('duration_hours','sum'),
            row_count = pd.NamedAgg('row_count','sum'),
            seg_count = pd.NamedAgg('seg_id','count'),
            has_alarm = pd.NamedAgg('has_alarm','max'),
            has_mech_alarm	= pd.NamedAgg('has_mech_alarm','max'),
            has_severemech_alarm =pd.NamedAgg('has_severemech_alarm','max'),
            has_heat_alarm	=pd.NamedAgg('has_heat_alarm','max'),
            no_mech_alarms	=pd.NamedAgg('no_mech_alarms','sum'),
            no_severemech_alarms =pd.NamedAgg('no_severemech_alarms','sum'),
            no_heat_alarms = pd.NamedAgg('no_heat_alarms','sum'),
            real_alarm = pd.NamedAgg('real_alarm','max')
           )
    survival_df['time'] = survival_df['maxtime'] - survival_df['mintime']
    return survival_df



def kmf_fit_model(surv_df) : 
    kmf = KaplanMeierFitter()
    n = surv_df.shape[0]
    failure_fld = "real_alarm"
    #failure_fld = f'has_alarm_gte_{duration}_hours'
    time, failure = surv_df['time'].dt.days, surv_df[failure_fld]
    kmf.fit(time, failure)
    year1_surv = kmf.predict(365)
    hy_surv = kmf.predict(182)
    plt.figure(figsize=(8,4))
    kmf.plot()
    plt.title(f"Kaplan-Meier curve (n={n})\nExpected 1-year survival: {round(year1_surv,4)}\nExpected half year survival: {round(hy_surv,4)}")
    plt.show()
    return kmf

# COMMAND ----------

def do_all ( aggby_journey, mech_must_have, heat_alarms, duration) : 
    agg = aggby_journey_based_on_input(aggby_journey, mech_must_have , heat_alarms , duration )
    seg = group_to_segments(agg)
    surv = segment_to_survival(seg)
    kmf = kmf_fit_model(surv)
    return agg, seg, surv, kmf

# COMMAND ----------

# MAGIC %md # zero hours

# COMMAND ----------

agg0, seg0, surv0, kmf0 = do_all(aggby_journey, mech_must_have = [41,31], heat_alarms = [53,62,63], duration = 0)

# COMMAND ----------

# MAGIC %md # 8 hours

# COMMAND ----------

agg8, seg8, surv8, kmf8 = do_all(aggby_journey, mech_must_have = [41,31], heat_alarms = [53,62,63], duration = 8)

# COMMAND ----------

# MAGIC %md # 4 hours

# COMMAND ----------

agg4, seg4, surv4, kmf4 = do_all(aggby_journey, mech_must_have = [41,31], heat_alarms = [53,62,63], duration = 4)

# COMMAND ----------

for x in [seg0, seg4, seg8] : 
    print(x['real_alarm'].sum() / x['has_alarm'].sum())

# COMMAND ----------

# MAGIC %md # No alarm codes

# COMMAND ----------

_, _, _, _ = do_all(aggby_journey, mech_must_have = [], heat_alarms = [53,62,63], duration = 0)
_, _, _, _ = do_all(aggby_journey, mech_must_have = [], heat_alarms = [53,62,63], duration = 4)
_, _, _, _ = do_all(aggby_journey, mech_must_have = [], heat_alarms = [53,62,63], duration = 8)

# COMMAND ----------

((1-np.array([0.9675,0.9808,0.9834]))/(1-np.array([0.4845,0.7191,0.7551])))
