# Databricks notebook source
# MAGIC %run "./A&M Config"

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

aggby_journey = (
    spark_ts
    .groupBy('seg_id','MechTempAlarm_status_group','MechTempAlarm_excursion_group')
    .agg(
        f.count('AssetID').alias('row_count'),
        f.min('EventDateTimeUTC').alias('mintime'),
        f.max('EventDateTimeUTC').alias('maxtime'),
        f.max('SevereMechTempAlarm').alias('SevereMechTempAlarm'),
        *(f.collect_set(x).alias(x) for x in alarm_code_fields)
    )
    .withColumn('all_alarms', reduce(f.array_union, alarm_cols))
    .select('seg_id','MechTempAlarm_status_group','MechTempAlarm_excursion_group','row_count','mintime','maxtime','SevereMechTempAlarm','all_alarms')
)

aggby_journey.display()

# COMMAND ----------

aggby_journey.count()

# COMMAND ----------

# MAGIC %md 
# MAGIC # How many events per segment?
# MAGIC Most only have one event (meaning no moving to heat)
# MAGIC 
# MAGIC Those that have at least one transition sometimes bounce around a lot

# COMMAND ----------

aggby_journey.groupBy('seg_id').count().groupBy('count').agg(f.count('seg_id').alias('n')).sort('count').display()

# COMMAND ----------

# MAGIC %md 
# MAGIC # Frequent pattern mining

# COMMAND ----------

from pyspark.ml.fpm import FPGrowth
try : 
    df.unpersist()
except : 
    pass
df = (
    aggby_journey
    .withColumn('mech_alarms', f.array_intersect(mech_fail_alarms_array, col('all_alarms')))
    .withColumn('heat_alarms', f.array_intersect(temp_alarms_array, col('all_alarms')))
    .withColumn('severemech_alarms', f.array_intersect(severe_mech_fail_alarms_aray, col('all_alarms')))
    .withColumn('duration', (f.unix_timestamp(col('maxtime')) - f.unix_timestamp(col('mintime'))))
    .withColumn('duration_hours', col('duration') / (60**2))
    .withColumn('has_alarm', f.when(col('MechTempAlarm_excursion_group').contains('notalarm'), lit(0)).otherwise(lit(1)))
).cache()
df.display()

# COMMAND ----------

def create_fpg_model(itemsCol, minSupport, minConfidence, data) : 
    fpg = FPGrowth(itemsCol = itemsCol, minSupport = minSupport, minConfidence = minConfidence)
    fpg_model = fpg.fit(data)
    return fpg_model


filter_df_array = lambda data, arraycol : data.filter(f.size(col(arraycol)) > 0).filter(col('has_alarm')==1)

fpg_mech = create_fpg_model(itemsCol = 'mech_alarms', 
                            minSupport = 0.001, 
                            minConfidence = 0.05,
                            data = filter_df_array(df, 'mech_alarms')
                           )
fpg_sevmech = create_fpg_model(itemsCol = 'severemech_alarms', 
                               minSupport = 0.001, 
                               minConfidence = 0.05,
                               data = filter_df_array(df, 'severemech_alarms')
                              )
fpg_heat = create_fpg_model(itemsCol = 'heat_alarms', 
                            minSupport = 0.001, 
                            minConfidence = 0.25,
                            data = filter_df_array(df, 'heat_alarms')
                           )



# COMMAND ----------

fpg_mech.freqItemsets.display()

# COMMAND ----------

fpg_sevmech.freqItemsets.display()

# COMMAND ----------

fpg_sevmech.freqItemsets.select('freq').agg(f.sum('freq')).show()

# COMMAND ----------

(667+207)/1205

# COMMAND ----------

fpg_heat.freqItemsets.display()

# COMMAND ----------

# MAGIC %md 
# MAGIC 
# MAGIC ## Distribution by alarm code

# COMMAND ----------

def calculate_metrics_freqitems(df, fpg_model, groupbyFields, aggdict) : 
    freq_itemsets = fpg_model.freqItemsets
    itemsCol = fpg_model.getItemsCol()
    
    cross_df = (
        df
        .crossJoin(freq_itemsets)
        .filter(f.size(f.array_intersect(col('items'), col(itemsCol))) == f.size(col('items')))
        .withColumn('alarm_count', f.size(col(itemsCol)))
        .groupBy(groupbyFields)
        .agg(
            *(v[0](col(v[1])).alias(k) for k,v in aggdict.items())
        )
    )
    return cross_df
    
aggdict = {
    'duration_hours_mean' : [f.mean, 'duration_hours'],
    'duration_hours_std' : [f.stddev, 'duration_hours'],
    #'approx_med_duration' : [lambda x : f.approxQuantile(x, 0.5, 0.01), 'duration_hours'],
    'avg_len_alarms' : [f.mean, 'alarm_count'],
    'std_len_alarms' : [f.stddev, 'alarm_count'],
    'count' : [f.count, 'duration'],
    'durations' : [f.collect_list, 'duration_hours']
}

df_alarmagg = calculate_metrics_freqitems(df.filter(col('has_alarm')==1), fpg_sevmech, 'severemech_alarms', aggdict).sort(col('count').desc())
#df_alarmagg.display()

# COMMAND ----------

cols = df_alarmagg.columns
dfpd = df_alarmagg.select(*cols[:-1] , f.explode(cols[-1]).alias(cols[-1])).toPandas()

# COMMAND ----------

dfpd['alarmsjoin'] = dfpd['severemech_alarms'].apply(lambda y : ','.join([repr(x) for x in y]))
dfpd[['alarmsjoin','durations']].groupby('alarmsjoin').agg([lambda x : np.percentile(x, 25), np.median,lambda x : np.percentile(x, 75), 'count']).sort_values(('durations','count'))
#dfpd.dtypes

# COMMAND ----------

# MAGIC %md 
# MAGIC 
# MAGIC ##### Distribution
# MAGIC 
# MAGIC This doesn't account for some segments having periods in & out of heat alarms

# COMMAND ----------

def plot_subset(df, fltr, fld) : 
    plt.figure()
    x = df[fltr][fld]
    plt.hist(x, bins=190)
    plt.xlim((0,30))
    plt.show()
    
for i in ['30','31','30,31','16','16,31','5010'] : 
    plot_subset(dfpd, dfpd['alarmsjoin']==i, 'durations')

# COMMAND ----------

# MAGIC %md 
# MAGIC ## Distribution by segment
# MAGIC 
# MAGIC Mostly storage for long alarms - fpgrowth cause for duplicates

# COMMAND ----------

aggdict = {
    'duration_hours_mean' : [f.mean, 'duration_hours'],
    'duration_hours_std' : [f.stddev, 'duration_hours'],
    'duration_hours_sum' : [f.sum, 'duration_hours'],
    'avg_len_alarms' : [f.mean, 'alarm_count'],
    'std_len_alarms' : [f.stddev, 'alarm_count'],
    'count' : [f.count, 'duration'],
    'durations' : [f.collect_list, 'duration_hours']
}
df_alarmagg_seg = calculate_metrics_freqitems(df.filter(col('has_alarm')==1), fpg_sevmech, 'seg_id', aggdict).sort(col('duration_hours_sum').desc())
df_alarmagg_seg.display()

# COMMAND ----------

df.filter((col('has_alarm')==1) & (col('seg_id')=='185367S_st_2')).display()

# COMMAND ----------

# MAGIC %md
# MAGIC # What you need
# MAGIC 
# MAGIC ### Heat alarms
# MAGIC 
# MAGIC How many have mechanical alarm? how many by servity/duration? 
# MAGIC 
# MAGIC ### Mechanical alarms
# MAGIC 
# MAGIC How many have heat alarm (correlated)? How many by severity/duration? 

# COMMAND ----------

# MAGIC %md 
# MAGIC 
# MAGIC ## Heat Alarms
# MAGIC How often do they have mechanical alarms? bucket by duration

# COMMAND ----------

df_new = (
    df
    .withColumn('heat_alarm_ind', f.when(f.size('heat_alarms') > 0 ,lit(1)).otherwise(lit(0)))
    .withColumn('mech_alarm_ind', f.when(f.size('mech_alarms') > 0, lit(1)).otherwise(lit(0)))
)

df_new.groupBy('heat_alarm_ind', 'has_alarm').agg(f.mean('mech_alarm_ind'), f.count('all_alarms')).display()

# COMMAND ----------

aggdict = {
    'duration_hours_mean' : [f.mean, 'duration_hours'],
    'duration_hours_std' : [f.stddev, 'duration_hours'],
    'duration_hours_sum' : [f.sum, 'duration_hours'],
    'avg_heat' : [f.mean, 'heat_alarm_ind'],
    'avg_len_alarms' : [f.mean, 'alarm_count'],
    'std_len_alarms' : [f.stddev, 'alarm_count'],
    'count' : [f.count, 'duration'],
    'durations' : [f.collect_list, 'duration_hours']
}
df_alarmagg = calculate_metrics_freqitems(df_new, fpg_sevmech, 'severemech_alarms', aggdict).sort(col('count').desc())
#df_alarmagg.display()
#cols = df_alarmagg.columns
#dfpd = df_alarmagg.select(*cols[:-1] , f.explode(cols[-1]).alias(cols[-1])).toPandas()
#dfpd['alarmsjoin'] = dfpd['severemech_alarms'].apply(lambda y : ','.join([repr(x) for x in y]))
#dfpd[['alarmsjoin','durations']].groupby('alarmsjoin').agg([lambda x : np.percentile(x, 25), np.median,lambda x : np.percentile(x, 75), 'count']).sort_values(('durations','count'))
#dfpd
df_alarmagg.display()

# COMMAND ----------

# MAGIC %md 
# MAGIC # to do
# MAGIC 
# MAGIC - what is the distribution of mech/heat alarms time by segment (total)
# MAGIC - what is the distribution of mech/heat alarms time by excursion
# MAGIC - what is the distribution of number of excursions by shipment/storage (segm) 
# MAGIC - what codes tend to be longest (or combination)
# MAGIC - what is a reasonable cutoff length for catastrophic heat loss
# MAGIC - what is the survival curve for different cutoffs & what is reasonable
# MAGIC - what alarms are really failures

# COMMAND ----------

# MAGIC %md 
# MAGIC # Distribution of heat alarms
# MAGIC By segment (total)
# MAGIC 
# MAGIC Include counts & other heat alarms

# COMMAND ----------

aggdict = {
    'duration_hours_mean' : [f.mean, 'duration_hours'],
    'duration_hours_std' : [f.stddev, 'duration_hours'],
    'duration_hours_sum' : [f.sum, 'duration_hours'],
    'avg_heat' : [f.mean, 'heat_alarm_ind'],
    'avg_len_alarms' : [f.mean, 'alarm_count'],
    'std_len_alarms' : [f.stddev, 'alarm_count'],
    'count' : [f.count, 'duration'],
    'durations' : [f.collect_list, 'duration_hours']
}
df_alarmagg = calculate_metrics_freqitems(df_new, fpg_heat, 'heat_alarms', aggdict).sort(col('count').desc())
def explode_durations(df) : 
    cols = df.columns
    joinfunc = lambda y : ','.join([repr(x) for x in y])
    dfpd = df.select(*cols[:-1] , f.explode(cols[-1]).alias(cols[-1])).toPandas()
    dfpd[cols[0] + '_join'] = dfpd[cols[0]].apply(joinfunc)
    return dfpd

dfpd_heat = explode_durations(df_alarmagg)

#df_alarmagg.display()

# COMMAND ----------

dfpd_heat[dfpd_heat['heat_alarms_join']=='53']['durations'].hist(bins=150)

# COMMAND ----------

df = (df
      .withColumn('has_mech_alarm', f.when(f.size('mech_alarms') > 0, lit(1)).otherwise(lit(0)))
      .withColumn('has_severemech_alarm', f.when(f.size('severemech_alarms') > 0, lit(1)).otherwise(lit(0)))
      .withColumn('has_heat_alarm', f.when(f.size('heat_alarms') > 0, lit(1)).otherwise(lit(0)))
      .withColumn('no_mech_alarms', f.size('mech_alarms'))
      .withColumn('no_severemech_alarms', f.size('severemech_alarms'))
      .withColumn('no_heat_alarms', f.size('heat_alarms'))
     )
df.count()

# COMMAND ----------

heat_df = (df
          .filter(col('has_heat_alarm')==1)
          ).toPandas()

pd.cut(heat_df['duration_hours'],10)

# COMMAND ----------

heat_df['duration_decile'] = pd.qcut(heat_df['duration_hours'],10)
heat_decile_agg = heat_df.groupby('duration_decile').agg(
    mean_mech = pd.NamedAgg('has_mech_alarm', aggfunc='mean'),
    mean_sevmech = pd.NamedAgg('has_severemech_alarm', aggfunc='mean'),
    mean_no_mech = pd.NamedAgg('no_mech_alarms', aggfunc='mean'),
    mean_no_sevmech = pd.NamedAgg('no_severemech_alarms', aggfunc='mean'),
    mean_duration = pd.NamedAgg('duration_hours',aggfunc='mean')
)
heat_decile_agg

# COMMAND ----------

cats = heat_decile_agg.index.categories
lb_ub = [(x.left, x.right) for x in cats]
lb_ub_label = [repr(x[0]) + ' - ' + repr(x[1]) for x in lb_ub]
x_axis = range(len(lb_ub_label))
plt.plot(x_axis, heat_decile_agg['mean_mech'])
plt.plot(x_axis, heat_decile_agg['mean_sevmech'])
plt.legend(['pct mech','pct severe mech'])
plt.xlabel('hours')
plt.ylim((0,1))
plt.xticks(x_axis, lb_ub_label, rotation=75)
plt.title('Percent of heat alarms that have mechanical alarms by alarm duration')
plt.show()

# COMMAND ----------

# MAGIC %md 
# MAGIC # Mechanical alarms

# COMMAND ----------

mech_df = (df
          .filter(col('has_mech_alarm')==1)
          ).toPandas()

sevmech_df = (df
              .filter(col('has_severemech_alarm')==1)
             ).toPandas()

mech_df['duration_decile'] = pd.qcut(mech_df['duration_hours'],6)
sevmech_df['duration_decile'] = pd.qcut(sevmech_df['duration_hours'],5)
mech_decile_agg = mech_df.groupby('duration_decile').agg(
    mean_heat = pd.NamedAgg('has_heat_alarm', aggfunc='mean'),
    mean_sevmech = pd.NamedAgg('has_severemech_alarm', aggfunc='mean'),
    mean_no_heat = pd.NamedAgg('no_heat_alarms', aggfunc='mean'),
    mean_no_sevmech = pd.NamedAgg('no_severemech_alarms', aggfunc='mean'),
    mean_duration = pd.NamedAgg('duration_hours',aggfunc='mean')
)
sevmech_decile_agg = sevmech_df.groupby('duration_decile').agg(
    mean_heat = pd.NamedAgg('has_heat_alarm', aggfunc='mean'),
    mean_no_heat = pd.NamedAgg('no_heat_alarms', aggfunc='mean'),
    mean_duration = pd.NamedAgg('duration_hours',aggfunc='mean')
)


# COMMAND ----------

cats = mech_decile_agg.index.categories
lb_ub = [(x.left, x.right) for x in cats]
lb_ub_label = [repr(x[0]) + ' - ' + repr(x[1]) for x in lb_ub]
x_axis = range(len(lb_ub_label))
plt.plot(x_axis, mech_decile_agg['mean_heat'])
plt.plot(x_axis, mech_decile_agg['mean_sevmech'])
plt.legend(['pct heat','pct severe mech'])
plt.xlabel('hours')
plt.ylim((0,1))
plt.xticks(x_axis, lb_ub_label, rotation=75)
plt.title('Percent of mechanical alarms that have heat alarms by alarm duration')
plt.show()

# COMMAND ----------

cats = sevmech_decile_agg.index.categories
lb_ub = [(x.left, x.right) for x in cats]
lb_ub_label = [repr(x[0]) + ' - ' + repr(x[1]) for x in lb_ub]
x_axis = range(len(lb_ub_label))
plt.plot(x_axis, sevmech_decile_agg['mean_heat'])
#plt.plot(x_axis, sevmech_decile_agg['mean_sevmech'])
plt.legend(['pct heat',])#'pct severe mech'])
plt.xlabel('hours')
plt.ylim((0,1))
plt.xticks(x_axis, lb_ub_label, rotation=75)
plt.title('Percent of severe mechanical alarms that have heat alarms by alarm duration')
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC # Survival Analysis

# COMMAND ----------

try : aggby_journey_new.unpersist()
except : pass
aggby_journey_new = (
    spark_ts
    .groupBy('AssetName','seg_id','MechTempAlarm_status_group','MechTempAlarm_excursion_group')
    .agg(
        f.count('AssetID').alias('row_count'),
        f.min('EventDateTimeUTC').alias('mintime'),
        f.max('EventDateTimeUTC').alias('maxtime'),
        f.max('SevereMechTempAlarm').alias('SevereMechTempAlarm'),
        *(f.collect_set(x).alias(x) for x in alarm_code_fields)
    )
    .withColumn('all_alarms', reduce(f.array_union, alarm_cols))
    .select('AssetName','seg_id','MechTempAlarm_status_group','MechTempAlarm_excursion_group',
            'row_count','mintime','maxtime','SevereMechTempAlarm','all_alarms')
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
).cache()


# COMMAND ----------

journey = aggby_journey_new.toPandas()
journey.head()

# COMMAND ----------

# MAGIC %md ### create survival DF

# COMMAND ----------

# different alarms

alarm_durs = [0, 1, 3, 5, 10, 12, 18, 24, 36, 48,]
flds = []
for i in alarm_durs : 
    fldnm = f'has_alarm_gte_{i}_hours'
    flds.append(fldnm)
    journey[fldnm] = np.where((journey['has_alarm']==1) & (journey['duration_hours']>=i), 1, 0)
    
no_journies = journey.shape[0]
journey[flds].sum() / no_journies

# COMMAND ----------

flds_dur = []
for i, fld in zip(alarm_durs,flds) : 
    flddur = f"duration_hours_gte_{i}"
    flds_dur.append(flddur)
    journey[flddur] = np.where(journey[fld]==1,journey['duration_hours'],0)

# COMMAND ----------

# MAGIC %md ### agg by segment
# MAGIC not including model at this time

# COMMAND ----------

journey.columns

# COMMAND ----------

segment = journey.groupby(['AssetName','seg_id']).agg(
    row_count = pd.NamedAgg('row_count','sum'),
    mintime = pd.NamedAgg('mintime','min'),
    maxtime = pd.NamedAgg('maxtime','max'),
    duration = pd.NamedAgg('duration','sum'),
    duration_hours = pd.NamedAgg('duration_hours','sum'),
    has_alarm = pd.NamedAgg('has_alarm','max'),
    has_mech_alarm	= pd.NamedAgg('has_mech_alarm','max'),
    has_severemech_alarm =pd.NamedAgg('has_severemech_alarm','max'),
    has_heat_alarm	=pd.NamedAgg('has_heat_alarm','max'),
    no_mech_alarms	=pd.NamedAgg('no_mech_alarms','sum'),
    no_severemech_alarms =pd.NamedAgg('no_severemech_alarms','sum'),
    no_heat_alarms = pd.NamedAgg('no_heat_alarms','sum'),
    **{x : pd.NamedAgg(x, 'max') for x in flds},
    **{y : pd.NamedAgg(y, 'sum') for y in flds_dur}
).reset_index()

# COMMAND ----------

surv_df = segment.set_index(['AssetName','mintime']).sort_index()
fail_flds = []
for i,fld in zip(alarm_durs, flds) : 
    fail_fld_i = f"failure_dur_{i}"
    fail_flds.append(fail_fld_i)
    surv_df[fail_fld_i] = surv_df.groupby([pd.Grouper(level='AssetName')])[fld].cumsum()
surv_df.head()

# COMMAND ----------

exclude_flds = []
for i, fld in zip(alarm_durs, fail_flds) : 
    exclude_fld_i = f"exclude_at_{i}"
    exclude_flds.append(exclude_fld_i)
    surv_df[exclude_fld_i] = np.where(surv_df.groupby(pd.Grouper(level='AssetName'))[fld].shift(1) > 0, 1, 0)
surv_df

# COMMAND ----------

surv_df['mintime'] = surv_df.index.get_level_values(1)
surv_df = surv_df.droplevel(1)
surv_df

# COMMAND ----------

def create_survival_df(surv_df, duration) : 
    assert duration in alarm_durs, 'invalid alarm duration'
    alarm_ind_fld = f'has_alarm_gte_{duration}_hours'
    duration_fld = f"duration_hours_gte_{duration}"
    failure_fld = f"failure_dur_{duration}"
    exclude_fld = f"exclude_at_{i}"
    
    surv_dfc = surv_df.copy()
    surv_dfc = surv_dfc[surv_dfc[exclude_fld]==0]
    
    survival_df = surv_dfc.groupby(pd.Grouper(level='AssetName')).\
        agg(mintime = pd.NamedAgg(column='mintime', aggfunc='min'),
            maxtime = pd.NamedAgg(column='maxtime', aggfunc='max'),
            duration = pd.NamedAgg('duration','sum'),
            duration_hours = pd.NamedAgg('duration_hours','sum'),
            count = pd.NamedAgg('seg_id','count'),
            has_alarm = pd.NamedAgg('has_alarm','max'),
            has_mech_alarm	= pd.NamedAgg('has_mech_alarm','max'),
            has_severemech_alarm =pd.NamedAgg('has_severemech_alarm','max'),
            has_heat_alarm	=pd.NamedAgg('has_heat_alarm','max'),
            no_mech_alarms	=pd.NamedAgg('no_mech_alarms','sum'),
            no_severemech_alarms =pd.NamedAgg('no_severemech_alarms','sum'),
            no_heat_alarms = pd.NamedAgg('no_heat_alarms','sum'),
            **{
                alarm_ind_fld : pd.NamedAgg(alarm_ind_fld,'max'),
                duration_fld : pd.NamedAgg(duration_fld, 'sum'),
                failure_fld : pd.NamedAgg(failure_fld, 'max')
            }
           )
    survival_df['time'] = survival_df['maxtime'] - survival_df['mintime']
    return survival_df
surv_dfs = {i : create_survival_df(surv_df, i) for i in alarm_durs}

# COMMAND ----------

# MAGIC %md #### KM fitters

# COMMAND ----------

from lifelines import KaplanMeierFitter 
def kmf_fit_model(surv_df, duration) : 
    kmf = KaplanMeierFitter()
    n = surv_df.shape[0]
    failure_fld = f"failure_dur_{duration}"
    failure_fld = f'has_alarm_gte_{duration}_hours'
    time, failure = surv_df['time'].dt.days, surv_df[failure_fld]
    kmf.fit(time, failure)
    year1_surv = kmf.predict(365)
    plt.figure(figsize=(8,4))
    kmf.plot()
    plt.title(f"Kaplan-Meier curve for {duration} hour cutoff (n={n})\nExpected 1-year survival: {round(year1_surv,4)}")
    plt.show()
    return kmf
kmfs = {}    
for k,v in surv_dfs.items() : 
    kmfs[k] = kmf_fit_model(v, k)

# COMMAND ----------

#kmfs[3].event_table

# COMMAND ----------

# MAGIC %md 
# MAGIC # Multiple mechanical alarms (severe) with heat + duration > x hours?

# COMMAND ----------

surv_dfs[10]

# COMMAND ----------

# MAGIC %md # How often is each mechanical alarm on heat alarms? 

# COMMAND ----------

x=fpg_mech.freqItemsets.select('items').toPandas()['items'][:20]
duplist = [i for y in x for i in y ]
newlist = [x for i, x in enumerate(duplist) if x not in duplist[:i]]
newlist

# COMMAND ----------

for i in newlist : 
    heat_df[f'has_mech_{i}'] = np.where(heat_df['mech_alarms'].apply(lambda x : i in x), 1, 0)

# COMMAND ----------

heat_df

# COMMAND ----------

heat_decile_agg = heat_df.groupby('duration_decile').agg(
    mean_mech = pd.NamedAgg('has_mech_alarm', aggfunc='mean'),
    mean_sevmech = pd.NamedAgg('has_severemech_alarm', aggfunc='mean'),
    mean_no_mech = pd.NamedAgg('no_mech_alarms', aggfunc='mean'),
    mean_no_sevmech = pd.NamedAgg('no_severemech_alarms', aggfunc='mean'),
    mean_duration = pd.NamedAgg('duration_hours',aggfunc='mean'),
    **{f'mean_has_mech_{i}' : pd.NamedAgg(f'has_mech_{i}', aggfunc='mean') for i in newlist}
)
#heat_decile_agg


cats = heat_decile_agg.index.categories
lb_ub = [(x.left, x.right) for x in cats]
lb_ub_label = [repr(x[0]) + ' - ' + repr(x[1]) for x in lb_ub]
x_axis = range(len(lb_ub_label))
for i in newlist : 
    plt.plot(x_axis, heat_decile_agg[f'mean_has_mech_{i}'])
plt.legend([f"mech_{i}" for i in newlist])
plt.xlabel('hours')
plt.ylim((0,0.3))
plt.xticks(x_axis, lb_ub_label, rotation=75)
plt.title('Percent of heat alarms that have mechanical alarms by alarm duration')
plt.show()

# COMMAND ----------

heat_df['mech_count']=heat_df['mech_alarms'].apply(lambda x : len(x))
heat_df['sevmech_count']=heat_df['severemech_alarms'].apply(lambda x : len(x))
heat_df['nonsevmech_count']=heat_df.apply(lambda x : len(x['mech_alarms']) - len(x['severemech_alarms']), axis=1)

heat_decile_agg = heat_df.groupby('duration_decile').agg(
    mean_mech = pd.NamedAgg('has_mech_alarm', aggfunc='mean'),
    mean_sevmech = pd.NamedAgg('has_severemech_alarm', aggfunc='mean'),
    mean_no_mech = pd.NamedAgg('mech_count', aggfunc='mean'),
    mean_no_sevmech = pd.NamedAgg('sevmech_count', aggfunc='mean'),
    mean_no_nonsevmech = pd.NamedAgg('nonsevmech_count', aggfunc='mean'),
    mean_duration = pd.NamedAgg('duration_hours',aggfunc='mean'),
    **{f'mean_has_mech_{i}' : pd.NamedAgg(f'has_mech_{i}', aggfunc='mean') for i in newlist},
    
)

for i in ['mean_no_mech','mean_no_sevmech', 'mean_no_nonsevmech'] : 
    plt.plot(x_axis, heat_decile_agg[i])
plt.legend(['mech','sevmech','nonsevmech'])
plt.xlabel('hours')
plt.ylim((0,0.8))
plt.xticks(x_axis, lb_ub_label, rotation=75)
plt.title('Percent of heat alarms that have mechanical alarms by alarm duration')
plt.show()

# COMMAND ----------

pivdf = pd.pivot_table(heat_df,values='seg_id',index='duration_decile',columns='mech_count',aggfunc='count')
#.plot(kind='bar',stacked=True)
plt.figure(figsize=(10,15))
#pivdf.iloc[:,1:].plot(kind='bar',stacked=True)
pivdf2 = pivdf / pivdf.sum(axis=1).max()
pivdf2.iloc[:,1:].plot(kind='bar',stacked=True)

# COMMAND ----------

pivdf = pd.pivot_table(heat_df,values='seg_id',index='duration_decile',columns='sevmech_count',aggfunc='count')
#.plot(kind='bar',stacked=True)
plt.figure(figsize=(10,15))
#pivdf.iloc[:,1:].plot(kind='bar',stacked=True)
pivdf2 = pivdf / pivdf.sum(axis=1).max()
pivdf2.iloc[:,1:].plot(kind='bar',stacked=True)

# COMMAND ----------

pivdf = pd.pivot_table(heat_df,values='seg_id',index='duration_decile',columns='nonsevmech_count',aggfunc='count')
#.plot(kind='bar',stacked=True)
plt.figure(figsize=(10,15))
#pivdf.iloc[:,1:].plot(kind='bar',stacked=True)
pivdf2 = pivdf / pivdf.sum(axis=1).max()
pivdf2.iloc[:,1:].plot(kind='bar',stacked=True)

# COMMAND ----------

heat_df[[f'has_mech_{i}' for i in newlist]].mean().T

# COMMAND ----------

# MAGIC %md
# MAGIC # Realistic severe codes/combos

# COMMAND ----------

super_severe = [100,35,]

# COMMAND ----------

journey.groupby('seg_id')['AssetName'].count().sort_values(ascending=False).head(70)

# COMMAND ----------

journey[journey['seg_id']=='2036106MHR_sh_54'].sort_values('MechTempAlarm_status_group')
