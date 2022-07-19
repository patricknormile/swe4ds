# Databricks notebook source
#the usual imports
import pandas as pd
import numpy as np
from pandas._libs.tslibs.timestamps import Timestamp
from pandas.io.pytables import dropna_doc
from scipy.stats import ttest_ind
import matplotlib.pyplot as plt
from scipy.stats.morestats import binom_test 
from scipy.stats import pearsonr
import seaborn as sns 
import matplotlib.dates as md
from IPython.display import display
from statsmodels.stats import weightstats
import scipy.stats as stats
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator
from pyspark.sql import SparkSession
import time

# COMMAND ----------

# MAGIC %md
# MAGIC ###Remake all necessary tables. Need to have: 1. Temp Excursion table 2. Raw temp data table 3. Light excursion table. 

# COMMAND ----------

#path_te table is made using databricks query " PATH te 2021 take 2 ". Query is filtered for excursions happening between sept-dec 2021, for all devices associated with PATH. 
path_te = spark.sql('select * from path_te_2021')
path_te = path_te.toPandas()
path_te = path_te.sort_values(by = 'exc_start_date_time').reset_index()
path_te.head()

# COMMAND ----------

#raw temp data table made using databricks query "path_temp_data_pull". Query has filtered out temp readings over 25C to avoid confusion with ambient data. Pulls all devices associated w/PATH. 
path_temps = spark.sql('select * from path_temp_data_2021')
path_temps = path_temps.toPandas()
path_temps.head()

# COMMAND ----------

#light excursion data table made using databricks query "path_light_exc_2021", restricts to only light excursions happening between sept 1 and dec 31 202
path_le = spark.sql('select * from path_le_2021')
path_le = path_le.toPandas()
path_le.head()

# COMMAND ----------

# MAGIC %md
# MAGIC ####Data is all in notebook now. First, apply device location labels. 

# COMMAND ----------

#next, add column that labels each excursion as being in standard cold box (SCB), freeze prevent cold box (FPCB), or freezer (F). info grabbed from nepal folder, cold box spreadsheet in gdrive.
SCB_devices = ['420f3970', '420a5945', '420a6747', '420a1766', '420839ca', '420bacac', '420b29a1']
FPCB_devices = ['42088165', '420aa49c', '420a1fe5', '420bf463','420d87c4']
F_devices = ['42085905', '420922ca', '42084493', '420a9440',  '420dae8f', '420b1016']

# COMMAND ----------

#define a function to label each row with the right device.
def device_location(device):
    if device in SCB_devices:
        return 'SCB'
    elif device in FPCB_devices:
        return 'FPCB'
    elif device in F_devices:
        return 'F'
    else:
        'INVALID'

# COMMAND ----------

#apply device location labels to temp excursion data
path_te['device_location'] = path_te['device_id_med'].apply(lambda x: device_location(x))
#check for what made it in
path_te.device_location.unique()
#nice, one of everything. 

# COMMAND ----------

#apply device location labels to temperature data. 
path_temps['device_location'] = path_temps['device_id'].apply(lambda x: device_location(x))
#check for what made it in
path_temps.device_location.unique()
#nice, one of everything. 

# COMMAND ----------

#apply device location labels to light excursion data. 
path_le['device_location'] = path_le['device_id'].apply(lambda x: device_location(x))
#check for what made it in
path_le.device_location.unique()
#freezer and scb, as expected  

# COMMAND ----------

# MAGIC %md
# MAGIC ####Freezer Analysis

# COMMAND ----------

# MAGIC %md
# MAGIC ###Requested Insights
# MAGIC * Estimation of length/frequency of door openings using light data
# MAGIC * Max/min/mean freezer temps
# MAGIC 
# MAGIC n.b. I also did freezer excursions below because I was curious. but they didn't ask for that so it's not in the presentation.

# COMMAND ----------

#Temps data has a lot of duplicates that don't look like duplicates because of weird shipment start/stop times. drop duplicates based on recorded date, that's most reliable indicator of a duplicate here. 
path_temps = path_temps.drop_duplicates(subset = 'recorded_at', keep = 'first', ignore_index = True)
path_temps

# COMMAND ----------

# DBTITLE 1,Freezer Excursion Counts 
#subset to freezer devices
path_te_f = path_te[path_te.device_location == 'F']
#get month from excursion start time 
path_te_f['exc_start_month'] = pd.DatetimeIndex(path_te_f['exc_start_date_time']).month
#group by device id, then by month
path_te_f_grouped = path_te_f.groupby(by = ['exc_start_month'])['exc_id'].count().to_frame()
path_te_f_grouped = path_te_f_grouped.reset_index()
##Graph these excursion counts for freezers by month
path_te_f_grouped
plt.figure(figsize = (24,10))
clr = ['#FCD873']
bar = sns.barplot(x = 'exc_start_month', y = 'exc_id', data = path_te_f_grouped, palette = clr )
bar.set_title('Monthly Excursion Counts for Freezer Devices')
bar.set_xlabel('Excursion Start Month')
bar.set_ylabel('Excursion Count')

# COMMAND ----------

#get freezer devices for temp analysis
path_temps_f = path_temps[path_temps.device_location == 'F']
path_temps_f

# COMMAND ----------

#descriptive temp stats for each freezer device (min/max/mean data request.)
path_temps_f_describe = path_temps_f.groupby(['device_id'])['temperature'].describe()
path_temps_f_describe
#put it in the ppt. 

# COMMAND ----------

#estimating door openings using light excursion data on freezers. 
path_le_f = path_le[path_le.device_location == 'F']
path_le_f

# COMMAND ----------

#light excursions on freezer device--descriptive statistics. 
# This is for indicator of interest: Estimation of length and frequency of door openings using light data. 
path_le_f.describe()
#Here's what this means in terms of door openings. 
# 1. There were 95 freezer door openings from Sept 1, 2021 - Dec 31, 2021. 
# 2. The average length of a door opening was 3.44 min, or 3 min 26 seconds. 
# 3. The minimum freezer opening length was 4.58 seconds. 
# 4. The maximum freezer opening length was 14.35 min, or 14 min 21 seconds. 
# 5. The median freezer opening length was 2 min (take with a grain of salt with any weirdness in light_exc table.)

# COMMAND ----------

##Grab freezer temp data for each device 
##Grab lux events above 10 for each device
##graph freezer time/temp data for each device, and graph the lux events 
#do all of above for one fridge, then make it a looooop. 
for device in path_temps_f['device_id'].unique():
    plt.figure(figsize = (24,10))
    plt.title(label = f'Freezer Time-Temperature With Light Events--Device {device}', size = 24)
    plt.xlabel(xlabel = 'Recorded Date', size = 16)
    plt.ylabel(ylabel = 'Temperature (C)', size = 16)
    current_device = path_temps_f[path_temps_f['device_id'] == device]
    lux_lines = []
    for reading in current_device['lux']:
        if reading > 10:
            lux_lines.append(current_device.loc[current_device['lux']==reading,'recorded_at'].iloc[0])
    sns.lineplot(data = current_device, x = 'recorded_at', y = 'temperature', color = '#42718D', linewidth = 2.5)
    plt.vlines(x = lux_lines, color = 'r', ymin = -25, ymax = 20, linewidth = 0.5)
    plt.hlines(y =[-15, -25], xmin = current_device.recorded_at.min(), xmax = current_device.recorded_at.max(), color = 'g')

# COMMAND ----------

# MAGIC %md
# MAGIC #SCB Metric Requests
# MAGIC * Holdover Time
# MAGIC * VVM
# MAGIC * MKT
# MAGIC * Cooldown Time
# MAGIC 
# MAGIC n.b. they also wanted us to estimate ice pack placement. i'm just assuming the first reading is the ice pack placement. 

# COMMAND ----------

# MAGIC %md
# MAGIC  Each SCB requires different upper and lower bounds for their dates in order for their holdover time to be calculated correctly, so I am saving this loop here for posterity, and using it in pieces to generate each graph individually. 

# COMMAND ----------

#First, retrieve subset of time/temp/light data for SCBs based on raw temp data.
path_temps_scb = path_temps[path_temps['device_location'] == 'SCB']
#make a separate df for each scb device. devices are: 420bacac, 420a1766, 420a647. 
path_temps_scb_bacac = path_temps_scb[path_temps_scb['device_id'] == '420bacac']
path_temps_scb_1766 = path_temps_scb[path_temps_scb['device_id'] == '420a1766']
path_temps_scb_6747 = path_temps_scb[path_temps_scb['device_id'] == '420a6747']
#subset each df on its relevant dates. These were decide largely by visual inspection and by eliminating temp readings over 15C. for bacac and 766, when you eliminate readings over 15C, there is a jump in the data from sept 4 to oct 1 (bacac) and from sept 2 to around oct 1 (766). for 6747, the data actually doesn't need date subsetting when you remove readings over 15C, it all makes sense. 
#####################################################################
#subset temps, then relevant dates. 
path_temps_scb_bacac = path_temps_scb_bacac[path_temps_scb_bacac['temperature'] < 15]
path_temps_scb_1766 = path_temps_scb_1766[path_temps_scb_1766['temperature'] < 15]
path_temps_scb_6747 = path_temps_scb_6747[path_temps_scb_6747['temperature'] < 15]
#########################################################################
#now subset relevant dates for all except 6747.
mask_bacac = (path_temps_scb_bacac['recorded_at'] > '2021-09-01') & (path_temps_scb_bacac['recorded_at'] <= '2021-09-05')
mask_1766 = (path_temps_scb_1766['recorded_at'] > '2021-09-01') & (path_temps_scb_1766['recorded_at'] <= '2021-09-05')
path_temps_scb_bacac = path_temps_scb_bacac.loc[mask_bacac]
path_temps_scb_1766 = path_temps_scb_1766.loc[mask_1766]
path_temps_scb_1766
#maybe make a list of dfs and loop thru from there?? 
scbs = [path_temps_scb_bacac, path_temps_scb_1766, path_temps_scb_6747]

# COMMAND ----------

#Loop thru scbs list of dfs...probs not the most efficient computationally but for this weird case i feel it works. 
for df in scbs:
    plt.figure(figsize = (24,10))
    plt.title(label = f'Standard Cold Box Time-Temperature With Light Events--Device {df.device_id.unique()}', size = 24)
    plt.xlabel(xlabel = 'Recorded Date', size = 16)
    plt.ylabel(ylabel = 'Temperature (C)', size = 16)
    plt.hlines(y = 10, xmin = df.recorded_at.min(), xmax = df.recorded_at.max(), color = 'g')
    lux_lines = []
    for reading in df['lux']:
        if reading > 10:
            lux_lines.append(df.loc[df['lux']==reading,'recorded_at'].iloc[0])
    sns.lineplot(data = df, x = 'recorded_at', y = 'temperature', color = '#063554', linewidth = 2)
    plt.vlines(x = lux_lines, color = 'r', ymin = -20, ymax = 15)
    #FUCK YEAH IT WORKED!!! bow before me

# COMMAND ----------

#Now let's get exact SCB temps to calculate holdover time, using scbs list of dfs. 
# holdover time = time difference between first instance of under 10C temp readings 
#need to find min date value where temp <10, and AFTER that date, min date value where temp >10. 
#use dictionary to store beginning of holdover times..
holdover_starts = {}
#grab all dates where temperature is less than 10 for each device
for df in scbs:
    for device in df['device_id'].unique():
        current_device = df[df['device_id'] == device]
        holdover_starts[device] = []
    for reading in current_device['temperature']:
        if reading < 10:
            holdover_starts[device].append(current_device.loc[current_device['temperature']==reading,'recorded_at'].iloc[0])
holdover_starts
#grab minimum date only where temp is <10 for each device--that's the start of holdover time calcs for each device. 
for device in holdover_starts:
    holdover_starts[device] = min(holdover_starts[device])
holdover_starts
# #now, need to find (for each device in the above dictionary), the minimum date where temp >10, but AFTER the timestamp in the holdover_starts dict.
# #use dictionary to store holdover ends. 
holdover_ends = {}
#grab all dates where temp is greater than 10 AND the date of that temp reading is greater than the dates in the holdover_starts dictionary
for df in scbs:
    for device in df['device_id'].unique():
        current_device = df[df['device_id'] == device]
        holdover_ends[device] = []
    for reading in current_device['temperature']:
        if reading >= 10 and current_device.loc[current_device['temperature']==reading,'recorded_at'].iloc[0] > holdover_starts[device]:
            holdover_ends[device].append(current_device.loc[current_device['temperature']==reading,'recorded_at'].iloc[0])

# #get the minimum date from the above dict, that's the end of holdover time calcs for each device. 
for device in holdover_ends:
    holdover_ends[device] = min(holdover_ends[device])
holdover_ends
# #subtract holdover start times from holdover end times to get holdover times. 
holdover_times = {key: holdover_ends[key] - holdover_starts.get(key,0) for key in holdover_ends}
holdover_times

#these values make a ton of sense--we wouldn't expect holdover time to be much longer than a day or two.

# COMMAND ----------

#cooldown times--should just be holdover start time - first record (because first record is best we're going to get for when an ice pack was placed)
cooldowns = {}
for df in scbs:
    for device in df['device_id'].unique():
        current_device = df[df['device_id'] == device]
        cooldowns[device] = []
    cooldown = holdover_starts[device] - df['recorded_at'].min()
    cooldowns[device].append(cooldown)
cooldowns
#i would say the 15 min one makes the most sense--but the other values are fine.

# COMMAND ----------

##vvm 
def get_vvm_percent_life_lost(series, time_interval_minutes, vvm_type):
    ''' Calculates vvm percent life loss.
    Returns percent of life lost for a series of temperature readings with
    the same time interval.
        Example:
                import pandas as pd
                my_series = pd.Series([5,5,5,5,5])
                get_vvm_percent_life_lost(my_series, 10, vvm_type=2)
    Keyword arguments:
    series -- pandas.series of temperature readings in Celsius
    time_interval_minutes -- number of minutes between temperature readings
    vvm_type -- integer equal to 2, 7, 14 or 30 designating the vvm type
    '''

    return((series.apply(lambda t: get_vvm_one_point(t, time_interval_minutes, vvm_type))).sum())


def get_vvm_percent_life_lost_series(series, time_interval_minutes, vvm_type):
    ''' Calculates vvm percent life loss.
    Returns series of percent of life lost at each reading for a series of temperature readings with
    the same time interval.
    Example:
        import pandas as pd
        my_series = pd.Series([5,5,5,5,5])
        get_vvm_percent_life_lost_series(my_series, 10, vvm_type=2)
    Keyword arguments:
    series -- pandas.series of temperature readings in Celsius
    time_interval_minutes -- number of minutes between temperature readings
    vvm_type -- integer equal to 2, 7, 14 or 30 designating the vvm type
    '''

    return((series.apply(lambda t: get_vvm_one_point(t, time_interval_minutes, vvm_type))).cumsum())


def get_vvm_one_point(temperature, time_interval_minutes, vvm_type):
    '''Helper function calculating vvm life lost for one temperature and time.
    Returns percent of life lost for a single temperature reading and time interval.
    Example:
        get_vvm_one_point(3.5, 225*24*60, vvm_type=2)
    Keyword arguments:
    temperature -- A temperature readings in Celsius (float)
    time_interval_minutes -- number of minutes the temperature was held
    vvm_type -- integer equal to 2, 7, 14 or 30 designating the vvm type
    '''
    if vvm_type == 2:
        A = 1.4422e17
        E = 12429
    elif vvm_type == 7:
        A = 2.1532e18
        E = 13652
    elif vvm_type == 14:
        A = 1.0766e18
        E = 13652
    elif vvm_type == 30:
        A = 5.1131e17
        E = 13657

    days = time_interval_minutes/(60*24)
    return(A*np.exp(-E/(temperature+273.15))*days*100)

# COMMAND ----------

#next up, let's calculate vvm for scb boxes.. per PATH people they want to use VVM 2 profile.
#### VVM Type 2 for SCB cold box  #####
# First, get series of temp values, noting that I filtered out anything above 15 C already. 
vvm2s = {}
for df in scbs:
    for device in df['device_id'].unique():
        current_device = df[df['device_id'] == device]
        vvm2s[device] = []
        current_device_temp_series = current_device['temperature']
        vvm2 = get_vvm_percent_life_lost(current_device_temp_series, 1, 2)
        vvm2s[device].append(vvm2)
vvm2s

# COMMAND ----------

#mkt fxn
def get_mkt(H, temps, R=0.008314472):
    '''
    Calculates mean kinetic temperature. See
    https://en.wikipedia.org/wiki/Mean_kinetic_temperature
    Returns mean kinetic temperature in Celsius
    Keyword Arguments
    H --  float. activation energy. 83.14472 for vaccines.
    temps -- array of temperature values in Celsius
    '''
    temps_k = [t+273.15 for t in temps]
    numer = -H/R
    summand = [np.exp(-H/(R*T)) for T in temps_k]
    avg_summand = np.mean(summand)
    denom = np.log(avg_summand)
    result_k = numer/denom
    result_c = result_k - 273.15
    return(result_c)

# COMMAND ----------

#calculate mkt for scb boxes. 
mkts = {}
for df in scbs:
    for device in df['device_id'].unique():
        current_device = df[df['device_id'] == device]
        mkts[device] = []
        current_device_temp_series = current_device['temperature'].to_list()
        mkt = get_mkt(83.14472, current_device_temp_series)
        mkts[device].append(mkt)
mkts


# COMMAND ----------

# #freezing events for scbs--multiplying each freezing event by 1, each freezing record represents 1 min of freezing time. 
# freezing times
scbs_freezing = {}
for df in scbs:
    for device in df['device_id'].unique():
        current_device = df[df['device_id'] == device]
        scbs_freezing[device] = []
        for reading in current_device['temperature']:
            if reading <= 0:
                scbs_freezing[device].append(current_device.loc[current_device['temperature']==reading,'recorded_at'].iloc[0])
#finding the length of each list in the dictionary will tell you how many total minutes each device was freezing. 
for device in scbs_freezing:
    scbs_freezing[device] = len(scbs_freezing[device])
scbs_freezing

# COMMAND ----------

# MAGIC %md
# MAGIC ####Repeat Above Analysis with FPCB

# COMMAND ----------

#Get fpcb data. 
path_temps_fpcb = path_temps[path_temps['device_location'] == 'FPCB']
#remove data above 15C.
path_temps_fpcb = path_temps_fpcb[path_temps_fpcb['temperature'] < 15]
#restrict data to Sept 1-3 only, see explanations for SCB date restrictions, or PATH Phase 3, July 2022 Working Notes. for explanation. 
mask_fpcb = (path_temps_fpcb['recorded_at'] > '2021-09-01') & (path_temps_fpcb['recorded_at'] <= '2021-09-04')
path_temps_fpcb = path_temps_fpcb.loc[mask_fpcb]
path_temps_fpcb

# COMMAND ----------

#Graph fpcb data
for device in path_temps_fpcb['device_id'].unique():
    plt.figure(figsize = (24,10))
    plt.title(label = f'Freeze-Preventative Cold Box Time-Temperature With Light Events--Device {device}', size = 24)
    plt.xlabel(xlabel = 'Recorded Date', size = 16)
    plt.ylabel(ylabel = 'Temperature (C)', size = 16)
    current_device = path_temps_fpcb[path_temps_fpcb['device_id'] == device]
    plt.hlines(y = 10, xmin = current_device.recorded_at.min(), xmax = current_device.recorded_at.max(), color = 'g')
    lux_lines = []
    for reading in current_device['lux']:
        if reading > 10:
            lux_lines.append(current_device.loc[current_device['lux']==reading,'recorded_at'].iloc[0])
    sns.lineplot(data = current_device, x = 'recorded_at', y = 'temperature', color = '#063554', linewidth = 2.5)
    plt.vlines(x = lux_lines, color = 'r', ymin = -20, ymax = 15)

# COMMAND ----------

#Holdover Time

#use dictionary to store stuff.
holdover_starts = {}
#grab all dates where temperature is less than 10 for each device
for device in path_temps_fpcb['device_id'].unique():
    current_device = path_temps_fpcb[path_temps_fpcb['device_id'] == device]
    holdover_starts[device] = []
    for reading in current_device['temperature']:
        if reading < 10:
            holdover_starts[device].append(current_device.loc[current_device['temperature']==reading,'recorded_at'].iloc[0])
#grab minimum date only where temp is <10 for each device--that's the start of holdover time calcs for each device. 
for device in holdover_starts:
    holdover_starts[device] = min(holdover_starts[device])
holdover_starts
#now, need to find (for each device in the above dictionary), the minimum date where temp >10, but AFTER the timestamp in the holdover_starts dict.
#use dictionary to store holdover ends. 
holdover_ends = {}
#grab all dates where temp is greater than 10 AND the date of that temp reading is greater than the dates in the holdover_starts dictionary
for device in holdover_starts:
    current_data = path_temps_fpcb[path_temps_fpcb['device_id'] == device]
    holdover_ends[device] = []
    for reading in current_device['temperature']:
        if reading >= 10 and current_device.loc[current_device['temperature']==reading,'recorded_at'].iloc[0] > holdover_starts[device]:
            holdover_ends[device].append(current_device.loc[current_device['temperature']==reading,'recorded_at'].iloc[0])
#get the minimum date from the above dict, that's the end of holdover time calcs for each device. 
for device in holdover_ends:
    holdover_ends[device] = min(holdover_ends[device])
holdover_ends
#subtract holdover start times from holdover end times to get holdover times. 
holdover_times = {key: holdover_ends[key] - holdover_starts.get(key,0) for key in holdover_ends}
holdover_times
#this value doesn't make sense based on graph, but it's not terrible. 



# COMMAND ----------

#Cooldown Time
#cooldown times--should just be holdover start time - first record (because first record is best we're going to get for when an ice pack was placed)
cooldowns = {}
for device in path_temps_fpcb['device_id'].unique():
    cooldowns[device] = []
    current_device = path_temps_fpcb[path_temps_fpcb['device_id'] == device]
    cooldown = holdover_starts[device] - current_device['recorded_at'].min()
    cooldowns[device].append(cooldown)
cooldowns

# COMMAND ----------

##VVM
vvm2s = {}
for device in path_temps_fpcb['device_id'].unique():
    current_device = path_temps_fpcb[path_temps_fpcb['device_id'] == device]
    current_device_temp_series = current_device['temperature']
    vvm2s[device] = []
    vvm2 = get_vvm_percent_life_lost(current_device_temp_series, 1, 2)
    vvm2s[device].append(vvm2)
vvm2s

# COMMAND ----------

#MKT
mkts = {}
for device in path_temps_fpcb['device_id'].unique():
    current_device = path_temps_fpcb[path_temps_fpcb['device_id'] == device]
    current_device_temp_series = current_device['temperature'].to_list()
    mkts[device] = []
    mkt = get_mkt(83.14472, current_device_temp_series)
    mkts[device].append(mkt)
mkts

# COMMAND ----------

#freezing events for path_Temps_fpcb
path_temps_fpcb_freezing = path_temps_fpcb[path_temps_fpcb['temperature'] <= 0]
path_temps_fpcb_freezing

# COMMAND ----------


