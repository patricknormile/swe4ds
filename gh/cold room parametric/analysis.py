# Databricks notebook source
import pandas as pd

# COMMAND ----------

sql_query = """
with container_days_recording as (
select dc.container_id
			, datediff(max(dtrr.stopped_at), min(dtrr.started_at)) days_recording
from parsyl.prod_silver.device_container dc
left join parsyl.prod_silver.device_temp_recording_runs dtrr
on dtrr.device_id = dc.device_id
where
  dtrr.started_at > dc.associated_at --only device data after association
  AND
  (dtrr.stopped_at < dc.disassociated_at
  OR dc.disassociated_at is null
  )
group by dc.container_id
)


SELECT
  c.name company_name,
  cp.container_name,
  -- cp.container_type,
  cp.container_id,
  cp.place1_name place_1_name,
  cp.place1_type place_1_type,
  cp.place2_name place_2_name,
  cp.place2_type place_2_type,
  cp.place3_name place_3_name,
  cp.place3_type place_3_type,
  d.id device_id,
  dpc.profile_type device_profile_type,
  te.polarity exc_polarity,
  te.severity te_severity,
  te.exc_start_date_time te_start,
  te.exc_stop_date_time te_stop,
  cdr.days_recording

FROM
  parsyl.prod_silver.container cnt
  LEFT JOIN parsyl.prod_silver.device_container dc ON cnt.id = dc.container_id
  LEFT JOIN parsyl.prod_silver.device d ON dc.device_id = d.id
  LEFT JOIN parsyl.prod_silver.container_place cp ON dc.container_id = cp.container_id
  LEFT JOIN parsyl.prod_silver.device_profile_container dpc  ON dc.device_id = dpc.device_id
  LEFT JOIN parsyl.prod_silver.company c ON cnt.company_id = c.id
  LEFT JOIN parsyl.prod_silver.temperature_excursion te on te.device_id = dc.device_id
  LEFT JOIN container_days_recording cdr on cdr.container_id = dc.container_id
WHERE
  cp.container_type = 'coldroom'
  AND
  c.id IN ( '41a075d2-723f-11eb-aabf-87ef63a62483', ---PEV Niger
                'c7d5159c-e8f8-11eb-a0fe-c7994a1f3ff0', --- République Démocratique du Congo
                '1a54e9b6-512b-11eb-b051-5bda418286a7', --- Dépôt Central PEV MSAS
                '86cd7b58-b47a-11e8-bede-8fee55bd2cbe', --- Ministère de la Santé et de l'Action Sociale du Sénégal
                '94081000-cd52-11eb-bec5-7fbfe2b8e643', --- Burkina Faso DPV
                'fdb4578a-b820-11eb-9dd6-6f873ad30223', --- Côte d'Ivoire DCPEV
                'a649faf0-fb77-11eb-acd5-0f878c39c5a8'  --- PEV du Burundi
          )
ORDER BY
	c.name

"""

# COMMAND ----------

spark_df = sql(sql_query)
df = spark_df.toPandas()

# COMMAND ----------

df.head()

# COMMAND ----------

# rough goal is to get stats on
# X number of cold rooms
# monitored for Y number of days on average
# Z number of alarms

# COMMAND ----------

### number of containers, by country ###
num_containers = df.container_id.nunique()
print('num_containers ', num_containers)
num_containers_by_country = df.groupby('company_name').container_id.nunique().sort_values()
display(num_containers_by_country)

# COMMAND ----------

# validate there may be multiple devices per container
df.groupby('container_id').device_id.nunique().sort_values()
# in fact most containers have at least 2

# COMMAND ----------

######################
### time monitored ###
######################
container_days = df[['container_id', 'days_recording']].drop_duplicates()
container_days.sort_values(by='days_recording')
# everything looks fine corroborating the longest & shortest running containers against the web app (except the NaN, will drop row)

# COMMAND ----------

container_days.hist();

# COMMAND ----------

years_recorded = container_days.days_recording.sum() / 365
years_recorded

# COMMAND ----------

container_days.days_recording.median()

# COMMAND ----------

##############
### Alarms ###
##############
alarms_df = df[df.te_severity == 2]
cold_alarms_df = df[(df.te_severity == 2) & (df.exc_polarity==False)]

print('number of alarms by container')
display(alarms_df.groupby('container_id').size().sort_values())

print('\n\n number of cold alarms by container')
display(cold_alarms_df.groupby('container_id').size().sort_values())

# COMMAND ----------

print('alarms by country')
display(alarms_df.groupby('company_name').size().sort_values())

print('\n\n cold alarms by country')
display(cold_alarms_df.groupby('company_name').size().sort_values())

# COMMAND ----------

#43/103 fridges have at least one alarm
#15/103 fridges have at least one cold alarm
print('fridges w alarms ', alarms_df.container_id.nunique())
print('fridges w cold alarms ', cold_alarms_df.container_id.nunique())

# COMMAND ----------

#def power law/skewed distribution - a few containers have many alarms
print('distribution of num of alarms by container for containers with at least one alarm')
alarms_df.groupby('container_id').size().describe()

# COMMAND ----------

#if we insured all fridges for the first year, how many payouts would we expect?
#NOTE: there are much more precise ways to do this (survival analysis, etc)
#for expediency i will take a coarse approximation which should suffice for first pass


num_exc_df = alarms_df.groupby('container_id', as_index=False).size()
container_summary = pd.merge(container_days, num_exc_df, on='container_id', how='left')
container_summary['size'].fillna(0, inplace=True)
container_summary=container_summary[~container_summary.days_recording.isna()] #drops one container
container_summary

# COMMAND ----------

container_summary.plot(x='days_recording', y='size', kind='scatter')

# COMMAND ----------

container_summary['alarms_per_year'] = container_summary.apply(lambda row: 365*row['size']/row['days_recording'], axis=1)
container_summary.head(15)

# COMMAND ----------

container_summary.alarms_per_year.describe()

# COMMAND ----------

#coarse assumptions:
# fridges with alarms_per_year >= 1 had an alarm in the first year. <-- can improve this assumption, turn into probability
# fridges with alarms_per_year < 1 have a fractional probability of alarm in the first year
# look at stats, such as expected value, of the resulting distribution

def get_alarm_proba(x):
    if x >= 1:
        return(1)
    else:
        return(x)

container_summary['alarm_proba'] = container_summary.alarms_per_year.apply(get_alarm_proba)

# COMMAND ----------

container_summary.alarm_proba.describe()

# COMMAND ----------

container_summary[(container_summary.alarm_proba > 0) & (container_summary.alarm_proba < 1)]
#surprisingly, the outcome is binary.

# COMMAND ----------

output = pd.merge(df[['company_name', 'container_name', 'place_1_name', 'place_1_type', 'container_id']], container_summary, on='container_id')
output.drop_duplicates(inplace=True)

# COMMAND ----------

#copied this table to gdrive for Souley's inspection

country_stats = output.groupby('company_name', as_index=False).alarm_proba.agg({"size", "mean"}).sort_values('size')
# country_stats['mean'] = country_stats['mean'].apply(lambda x: round(x*100))
country_stats['mean'] = country_stats['mean'].apply(lambda x: round(x*100))
country_stats.rename(columns={'mean':'proba_alarm', 'size':'num_cold_rooms'}, inplace=True)
country_stats

# COMMAND ----------

#output the locations with an alarm for Souley's inspection
display(output) #downloaded this to gdrive...
