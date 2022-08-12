# Databricks notebook source
# MAGIC %md
# MAGIC ##Cargill Round 3
# MAGIC #####Review Concerns
# MAGIC * Are the stats correct? 
# MAGIC * Is the code doing everything I think it's doing in the comments?
# MAGIC * Any edits I could make to vizzes to make them more clear? 
# MAGIC * Any improvements I could make to the code? 

# COMMAND ----------

# MAGIC %md
# MAGIC ##Cargill Links-Lab Quality data is also stored in CSVs in this repo but google sheets links are included for posterity. 
# MAGIC [Cargill Instructions/Container Mapping](https://docs.google.com/document/d/1nc4QP-3g5G8FiZQTWYGhMuDN5iufHYFc/edit?usp=sharing&ouid=105077831047502912419&rtpof=true&sd=true)
# MAGIC 
# MAGIC 
# MAGIC [Cargill Device Placement Instructions](https://docs.google.com/document/d/15DKfBTOKQ3qmXm5kyWsSuy-NIAf2GrMeT_jbJs6PO9M/edit)
# MAGIC 
# MAGIC [Cargill Lab Quality Data--Used to Set Up Lab Quality Data DataFrame](https://docs.google.com/spreadsheets/d/1sLx_5JA_VwOzPeqrLTVVtgUTIO1HDHDI/edit?usp=sharing&ouid=105077831047502912419&rtpof=true&sd=true)
# MAGIC 
# MAGIC [Cargill Lab Quality Data--Comparison Data From Previous Rounds of Study (in gdrive due to old study data being in no longer used git repo)](https://docs.google.com/spreadsheets/d/10AMcys6hMA8BM5eaDqXSlYXUNSLss4lKc3qTg_ttfkk/edit?usp=sharing)

# COMMAND ----------

#usual imports
import datetime
from datetime import datetime
import pandas as pd
import numpy as np
from statsmodels.stats import weightstats
from pandas._libs.tslibs.timestamps import Timestamp
from pandas.io.pytables import dropna_doc
from scipy.stats import ttest_ind
import scipy.stats as stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd
import matplotlib.pyplot as plt 
from matplotlib.lines import Line2D
import matplotlib.patches as mpatches
import seaborn as sns 
import matplotlib.dates as md
from IPython.display import display
#helper fxns import (from filename import what u want)
import sys
import os
sys.path.append(os.path.abspath('../shared'))
from parsyl_colors import parsyl_blue, goldenrod, dark_navy
sns.set()
%matplotlib inline

# COMMAND ----------

# MAGIC %md
# MAGIC ####Functions & other reusable bits of code used throughout

# COMMAND ----------

# run_hypothesis_test fxn for lab metric data from Cargill--sample size will be low enough to merit t test.
def run_hypothesis_test(control,
                        treatment,
                        col):
    print(col)
    stat, p = ttest_ind(control[col], treatment[col], nan_policy='omit')
    print(f'control: {col}',control[col].mean())
    print(f'treatment: {col}',treatment[col].mean())
    print('p value is:', p)

# COMMAND ----------

#fxn that lets you put in whatever column you want and calculate the daily min/max in humidity grouped by that column. then makes the daily_min_maxes available outside of the fxn. 
#Q FOR Matt: the fatal flaw of this fxn is gonna be that it doesn't dynamically name the resulting df based on your inputs. adding the df name in {} doesn't do it...anyone know how to do this? stack overflow failed me. & honestly i'm not convinced it's that critical to do, it would just be sooo nice to have. 

#ok so the commented out version of this fxn will assign a name based on the experiment group, but i'm leaving it out since that's not really fitting with the use case here. leaving the commented version in case i want to use it another time. 
# def avg_daily_hum_ranges(df,col):
#     daily_max = df.groupby([col, 'Month_Day'])['humidity'].max().to_frame().reset_index()
#     daily_min = df.groupby([col, 'Month_Day'])['humidity'].min().to_frame().reset_index()
#     dynamic_name = str(df[col].iloc[0])
#     global daily_min_maxes
#     daily_min_maxes = daily_min.merge(daily_max, how = 'inner', on = [col, 'Month_Day'])
#     daily_min_maxes.columns = [f'{col}', 'month_day', 'min_humidity', 'max_humidity']
#     globals()[dynamic_name] = daily_min_maxes
#     return dynamic_name

def avg_daily_hum_ranges(df,col):
    daily_max = df.groupby([col, 'Month_Day'])['humidity'].max().to_frame().reset_index()
    daily_min = df.groupby([col, 'Month_Day'])['humidity'].min().to_frame().reset_index()
    global daily_min_maxes
    daily_min_maxes = daily_min.merge(daily_max, how = 'inner', on = [col, 'Month_Day'])
    daily_min_maxes.columns = [f'{col}', 'month_day', 'min_humidity', 'max_humidity']
    return daily_min_maxes
#this fxn will assign the daily min/maxes table a name based on the experiment group being investigated--i.e. if you're doing the "experiment" group, it will return the daily_min_maxes table, but named "Experiment", same for "Control"

# COMMAND ----------

#function for graphing individual time/humidity, takes a df and plots each device's time/humidity graph with its own line on the same graph.
def graph_individ_time_hum(df):
    plt.figure(figsize = (24,12))
    plt.ylabel(ylabel = 'Relative Humidity', size = 16)
    plt.xlabel(xlabel = 'Date', size = 16)
    plt.title(label = f'Humidity Time Series-{df.experimental_group.iloc[0]}', size = 16)
    avg_hum = df['humidity'].mean()
    for device in df['device_id'].unique():
        current_device = df[df['device_id'] == device]
        lineplot = sns.lineplot(data=current_device,
                    x='recorded_at',
                    y='humidity',
                    alpha=.5, color=parsyl_blue)

# COMMAND ----------

#fxn to graph different placements of devices within the container. 
def graph_different_placements(df):
    plt.figure(figsize = (24,12))
    #graph each device's time/temp graph individually
    for device in df['device_id'].unique():
        current_device = df[df['device_id'] == device]
        plt.title(label = f'Humidity Time Series with Device Placement--{df.experimental_group.iloc[0]}', size = 16)
        plt.xlabel(xlabel = 'Date', size = 16)
        plt.ylabel(ylabel = 'Relative Humidity', size = 16)
        #configure custom legend
        line1 = Line2D([0], [0], label= 'Back of Container', color= parsyl_blue)
        line2 = Line2D([0], [0], label= 'Inside Container Door', color= 'red')
        line3 = Line2D([0], [0], label= 'Inside Door-Outside Liner', color= 'red')
        line4 = Line2D([0], [0], label= 'Middle of Container', color= 'purple')
        line5 = Line2D([0], [0], label= 'Front of Container', color= 'green')
        control_lines = [line1, line2, line4, line5]
        experiment_lines = [line1, line3, line4, line5]
        #conditionally set legend based on experimental group
        if current_device.experimental_group.iloc[0] == 'Experiment':
            handles, labels = plt.gca().get_legend_handles_labels()  
            handles.extend(experiment_lines)
            plt.legend(handles=handles)
        else:
            handles, labels = plt.gca().get_legend_handles_labels()  
            handles.extend(control_lines)
            plt.legend(handles=handles)
        #do actual graphing and color lines differently depending on device placement 
        if 'back' in current_device['device_placement'].iloc[0]:
            back = sns.lineplot(data=current_device,
                    x='recorded_at',
                    y='humidity',
                    alpha=.5, color=parsyl_blue)
        elif 'inside' in current_device['device_placement'].iloc[0]:
            inside = sns.lineplot(data=current_device,
                    x='recorded_at',
                    y='humidity',
                    alpha=.5, color= 'red')
        elif 'middle' in current_device['device_placement'].iloc[0]:
            middle = sns.lineplot(data = current_device,
                                         x = 'recorded_at',
                                         y = 'humidity',
                                         alpha = 0.5, color = 'purple')
        elif 'front' in current_device['device_placement'].iloc[0]:
            middle = sns.lineplot(data = current_device,
                                         x = 'recorded_at',
                                         y = 'humidity',
                                         alpha = 0.5, color = 'green')

# COMMAND ----------

#add a marker called "main device placement" in the experiment df that says "inside liner" or "outside liner" to calculate effect size from there. 
def main_dev_placement(device_placement):
    if device_placement == 'inside_outside_liner':
        return 'outside liner'
    else:
        return 'inside liner'


# COMMAND ----------

#label devices with control (unlined) vs. experiment (lined)--from linked "Cargill Instructions" document above. 
control_devs = ['630af946','630f819c','6309cea4','6308ce01','630875a3','630f3555','630b32e4','630f4ac2','63099654','630e1fec','630f8569','630ae59a','630a0c80','630a8997','630a6e49','630bf090','63086ff3','630f8474','630d174f','630f8766']
experiment_devs = ['630a0c43','630fa0e6','630834cc','630f1c61','630bf1fe','63099715','630834cf','630b33e9','630bc513','630d70ea','630fa491','630f35a8','630f7a53','630e96f6','630f508f','630f4116','630a8539','630c57f4','6309a64a','630c02f4']

#also store parsyl colors for palette use later.
clrs = [parsyl_blue, goldenrod, dark_navy]

# COMMAND ----------

#label devices with location within container based on 2nd linked doc above, consolidated info is in first doc. 
back_container_devs = ['6308ce01','630f4ac2','630ae59a','630bf090','630f8766']
back_container_exp_devs = ['630f1c61','630b33e9','630f35a8','630f4116','630c02f4']
front_container_devs = ['630f819c','630f3555','630e1fec','630a8997','630f8474']
front_container_exp_devs = ['630fa0e6','63099715','630d70ea','630e96f6','630c57f4']
inside_door_devs = ['630af946','630875a3','63099654','630a0c80','63086ff3']
inside_door_outside_liner_exp_devs = ['630a0c43','630bf1fe','630bc513','630f7a53','630a8539']
middle_container_devs = ['6309cea4','630b32e4','630f8569','630a6e49','630d174f']
middle_container_exp_devs = ['630834cc','630834cf','630fa491','630f508f','6309a64a']

# COMMAND ----------

#get actual container number and devices in there--copied/pasted into "instructions" documen
devices = ['630c02f4','6309a64a','630c57f4','630a8539', '630f4116','630f508f','630e96f6','630f7a53','630f4ac2','630b32e4','630f3555','630875a3', '630ae59a','630f8569','630e1fec','63099654', '630f8766','630d174f','630f8474','63086ff3', '630f35a8','630fa491','630d70ea','630bc513','630bf090','630a6e49','630a8997','630a0c80', '630f1c61','630834cc','630fa0e6','630a0c43', '6308ce01','6309cea4','630f819c','630af946', '630b33e9','630834cf','63099715','630bf1fe']
containers = ['APZU4570248', 'APZU4570248', 'APZU4570248', 'APZU4570248', 'APZU4785673', 'APZU4785673', 'APZU4785673', 'APZU4785673', 'CMAU8238638', 'CMAU8238638', 'CMAU8238638', 'CMAU8238638', 'CMAU8278461', 'CMAU8278461','CMAU8278461','CMAU8278461', 'CMAU8288330', 'CMAU8288330', 'CMAU8288330', 'CMAU8288330', 'CMAU8355470', 'CMAU8355470', 'CMAU8355470', 'CMAU8355470', 'CMAU9141257', 'CMAU9141257', 'CMAU9141257', 'CMAU9141257', 'FSCN4564836','FSCN4564836', 'FSCN4564836', 'FSCN4564836', 'TCKU4727663', 'TCKU4727663', 'TCKU4727663', 'TCKU4727663',  'TGBU5241562', 'TGBU5241562', 'TGBU5241562', 'TGBU5241562']

container_dict = {'device_id': devices, 'container_placement': containers}
container_placements = pd.DataFrame(container_dict)
container_placements.head()

# COMMAND ----------

###Fxns for labeling data based on placement.###
#define fxn to label device placement within container
def device_placement(device):
    if device in back_container_devs:
        return 'back'
    elif device in back_container_exp_devs:
        return 'back'
    elif device in front_container_devs:
        return 'front'
    elif device in front_container_exp_devs:
        return 'front'
    elif device in inside_door_devs:
        return 'inside'
    elif device in inside_door_outside_liner_exp_devs:
        return 'inside_outside_liner'
    elif device in middle_container_devs:
        return 'middle'
    elif device in middle_container_exp_devs:
        return 'middle'
    else:
        'INVALID'
#define fxn to label container number
def container_label(device):
    if device in APZU4570248:
        return 'APZU4570248'
    if device in APZU4785673:
        return 'APZU4785673'
    if device in CMAU8238638:
        return 'CMAU8238638'
    if device in CMAU8278461:
        return 'CMAU8278461'
    if device in CMAU8288330:
        return 'CMAU8288330'
    if device in CMAU8355470:
        return 'CMAU8355470'
    if device in CMAU9141257:
        return 'CMAU9141257'
    if device in FSCN4564836:
        return 'FSCN4564836'
    if device in TCKU4727663:
        return 'TCKU4727663'
    if device in TGBU5241562:
        return 'TGBU5241562'

# COMMAND ----------

# MAGIC %md
# MAGIC ####Cargill Lab Quality Data

# COMMAND ----------

#cargill quality df--source linked above in "Cargill Lab Quality Data", but just reading csv from the repo.
cargill_quality = pd.read_csv('../data/cargill_r3_lab_data.csv')
cargill_quality
#run hypothesis testing on all cargill quality data
for col in ['mould_deltas','ins_dam_deltas','ffa_deltas', 'moisture_deltas']:
    run_hypothesis_test(cargill_quality[cargill_quality['Treatment'] == 'Control'], cargill_quality[cargill_quality['Treatment'] == 'Treatment'], col = col)

#no changes are statistically significant here. i will use these values in a table in the ppt, but won't save them here, no real point since none are significant. 

# COMMAND ----------

#import csv version of lab quality data
cargill_quality_rearrange = pd.read_csv('../data/cargill_lab_quality_r3_graphing_data.csv')
cargill_quality_rearrange.head()

#now graph cargill outcome data. 
plt.figure(figsize = (24,10))

sns.set(font_scale = 2)

lab_metrics_bar = sns.barplot(x = cargill_quality_rearrange['measures'], y = cargill_quality_rearrange['values'], hue = cargill_quality_rearrange['treatment'], ci = None, palette = clrs)

plt.legend(labels = ['Experiment', 'Control'], fontsize = 16)

lab_metrics_bar.set_title('Lab Quality Metrics: Treatment vs. Control', fontsize = 22, pad = 15)

lab_metrics_bar.set_xlabel('Shipment Quality Metric', fontsize = 20, labelpad = 15)

lab_metrics_bar.set_ylabel('Change from Departure to Arrival', fontsize = 20, labelpad = 15)

#annotate most notable changes--not going to put averages on the graph, i think that got really busy last time. 
#mold change is notable
lab_metrics_bar.text(x = -0.25, y = 5, s = "*")

#free fatty acid change is notable
lab_metrics_bar.text(x = 3, y = 2, s = "*")


# COMMAND ----------

#comparing previous rounds of study--bring in data from rounds 1 and 2. this data is from the final link in the "Cargill Links" section. 
#set up df. 
outcome_comparison = pd.read_csv('../data/cargill_round_comparison.csv')
outcome_comparison_control = outcome_comparison[outcome_comparison['treatment'] == 'Control']
outcome_comparison_experiment = outcome_comparison[outcome_comparison['treatment'] == 'Experiment']
outcome_comparison_experiment
#now graph
plt.figure(figsize = (26,14))

sns.set(font_scale = 2)

round_comparison_experiment = sns.barplot(x = 'measure', y = 'value', hue = 'study', data = outcome_comparison_experiment, palette = clrs, ci = None)

plt.legend(labels = ['First Round', 'Second Round', 'Third Round'])

round_comparison_experiment.set_title('Lab Quality Metrics: Experiment Group Compared Across Study Rounds', fontsize = 32, pad = 15)

round_comparison_experiment.set_xlabel('Shipment Quality Metric', fontsize = 24, labelpad = 15)

round_comparison_experiment.set_ylabel('Change from Departure to Arrival', fontsize = 24, labelpad = 15)

# COMMAND ----------

# MAGIC %md
# MAGIC ####Data Processing/Cleaning--Trek Data

# COMMAND ----------

#Grab Cargill time/temp/humidity data --aka Cargill Raw
cargill_raw = spark.sql('select * from cargill_temp_data')
cargill_raw = cargill_raw.toPandas()
cargill_raw.head()

# COMMAND ----------

#convert device id to string. 
cargill_raw['device_id'] = cargill_raw['device_id'].astype('str')


# COMMAND ----------

#apply labels to data
#incorporating np.where to improve code performance. 
cargill_raw['experimental_group'] = np.where(cargill_raw.device_id.isin(control_devs), 'Control', 'Experiment')
#use np.vectorize for device placements
func = np.vectorize(device_placement)
device_placements = func(cargill_raw['device_id'])
cargill_raw['device_placement'] = device_placements
#container placement
cargill_raw = cargill_raw.merge(container_placements, how = 'inner', on = 'device_id')
#adding a month-day column 
cargill_raw['Month_Day'] = cargill_raw['recorded_at'].dt.strftime('%m-%d')

cargill_raw

# COMMAND ----------

#store shipment start/end times from looking at web app--shipment table start/stops got messed up because they scanned devices twice
#only two valid starts--March 8 or March 9. The march 8 ones are pretty much March 9 as both were at 11:30 pm. gonna just store march 8 tho to encompass the widest possible range.
start_03_08 = '2022-03-08'
#store latest possible end time as june 15
end_06_15 = '2022-06-15' 
#label all rows with shipment start/stop
cargill_raw['shipment_start_time'] = start_03_08
cargill_raw['shipment_end_time'] = end_06_15
#take out data before or after the shipment start_end times. 
cargill_raw = cargill_raw[(cargill_raw['recorded_at'] >= start_03_08) & (cargill_raw['recorded_at'] <= end_06_15)]

# COMMAND ----------

#make experiment and control dfs.
cargill_experiment = cargill_raw[cargill_raw['experimental_group'] == 'Experiment']
cargill_control = cargill_raw[cargill_raw['experimental_group'] == 'Control']

# COMMAND ----------

# MAGIC %md
# MAGIC ####Humidity Analysis
# MAGIC #####Central Question: Did the liner packaging used in the experimental group insulate the devices from large swings in humidity? 
# MAGIC #####Hypothesis: The average daily range in humidity for the experimental group will be lower than the average daily range in humidity for the control group. 

# COMMAND ----------

def avg_daily_hum_ranges(df,col):
    daily_max = df.groupby([col, 'Month_Day'])['humidity'].max().to_frame().reset_index()
    daily_min = df.groupby([col, 'Month_Day'])['humidity'].min().to_frame().reset_index()
    global daily_min_maxes
    daily_min_maxes = daily_min.merge(daily_max, how = 'inner', on = [col, 'Month_Day'])
    daily_min_maxes.columns = [f'{col}', 'month_day', 'min_humidity', 'max_humidity']
    return daily_min_maxes

# COMMAND ----------

def daily_st_dev(df, col):
    global daily_stdev
    daily_stdev = df.groupby([col, 'Month_Day'])['humidity'].std().to_frame().reset_index()
    return daily_stdev

# COMMAND ----------

#use daily stdev fxn. recall that it returns daily_stdev df. 
daily_st_dev(cargill_raw, 'experimental_group')
control_daily_stdev_list = daily_stdev[daily_stdev['experimental_group'] == 'Control'].humidity.tolist()
experiment_daily_stdev_list = daily_stdev[daily_stdev['experimental_group'] == 'Experiment'].humidity.tolist()

experiment_daily_stdev_list = [x for x in experiment_daily_stdev_list if np.isnan(x) == False]

experiment_daily_stdev_list

# COMMAND ----------

#use control and experiment daily stdev lists to do a z test on whether there's a significant difference between control & experiment in the average daily range in humidity that each experienced. 
stat_daily_stdev, p_daily_stdev =  weightstats.ztest(x1 = control_daily_stdev_list , x2 = experiment_daily_stdev_list)
stat_daily_stdev = round(stat_avg_daily_stdev, 2)
# p_daily_stdev = round(p_avg_daily_stdev,9)
# #so the daily range difference is indeed significant! let's do effect size. 
avg_stdev_group = daily_stdev.groupby('experimental_group')['humidity'].mean().to_frame().reset_index()
avg_stdev_group

avg_stdev_control = avg_stdev_group[avg_stdev_group['experimental_group'] == 'Control'].humidity.iloc[0]

avg_stdev_experiment = avg_stdev_group[avg_stdev_group['experimental_group'] == 'Experiment'].humidity.iloc[0]

#Get % diff
perc_diff_daily_stdev = round(abs((avg_stdev_control - avg_stdev_experiment))/((avg_stdev_control + avg_stdev_experiment)/2)*100,2)

perc_diff_daily_stdev

p_daily_stdev

avg_stdev_experiment

# COMMAND ----------

# MAGIC %md
# MAGIC Null hypothesis above is that the avg daily range in humidity will be the same between the control and experiment groups, and w/ the p value being 0.0001 we can reject the null & say that the avg daily range in humidity between these two groups is in fact different...& the experiment group had less avg daily change in humidity. So now, let's graph it. 

# COMMAND ----------

#temporarily take out "inside door outside liner" device for the sake of the experiment vs. control graph, since that particular device was not actually inside the liner, it acts as more ambient humidity measure. Connor asked that I take it out. 
cargill_raw_minus_inside_outside = cargill_raw[cargill_raw['device_placement'] != 'inside_outside_liner']
#april 15 is a good spot on the x axis for annotations, save it here
annotation_position = cargill_raw_minus_inside_outside[cargill_raw_minus_inside_outside['Month_Day'] == '04-15'].recorded_at.iloc[0]

# COMMAND ----------

#graph experiment vs. control humidity over time. 
overall = plt.figure(figsize = (24,12))
for device in cargill_raw_minus_inside_outside['device_id'].unique():
    current_device = cargill_raw_minus_inside_outside[cargill_raw_minus_inside_outside['device_id'] == device]
    if current_device.iloc[0]['experimental_group'] == 'Experiment':
        experiment = sns.lineplot(data=current_device,
                    x='recorded_at',
                    y='humidity',
                    alpha=.5, color=parsyl_blue)
    else:
        control = sns.lineplot(data=current_device,
                    x='recorded_at',
                    y='humidity',
                    alpha=.5, color= 'red') 
plt.xlabel(xlabel = 'Date', size = 20)
plt.ylabel(ylabel = 'Relative Humidity', size = 20)
plt.title(label='Experiment vs. Control Packaging - Relative Humidity Time Series', size = 20)
#lined and unlined designations i just kept tripping over my words. i'm just gonna call them experiment and control.
plt.legend(labels = ['Experiment', 'Control'], fontsize = 16)
plt.text(x = annotation_position, y = 50, s = f'Experimental packaging experienced {perc_diff_daily_stdev}% less average daily standard deviation in humidity \nfrom shipment start to finish than control counterparts, and the \ndifference was statistically significant (p = 0.0001).', size = 16)

# COMMAND ----------

#Ask from Connor: graph one container's device data for control data and one for experiment data, so that in the preso we can show them a less busy graph that contrasts experiment vs. control, then show the busier graphs with all the devices. 
#Experiment Container: FSCN4564836
exp_cnt = cargill_raw[cargill_raw['container_placement'] == 'FSCN4564836']
#remove device that was not actually monitoring inside the liner.
exp_cnt = exp_cnt[exp_cnt['device_placement']!= 'inside_outside_liner']
#Control Container: CMAU8288330	
control_cnt = cargill_raw[cargill_raw['container_placement'] == 'CMAU8288330']
#fxn for graphing both
graph_individ_time_hum(exp_cnt)
graph_individ_time_hum(control_cnt)

# COMMAND ----------

#calculate some humidity deltas to compare between. --exp container first.
#use daily_stdev fxn, recall that it returns daily_stdev as a df. 
daily_st_dev(exp_cnt,'container_placement')
example_exp_cnt_avg_hum_range = daily_stdev.humidity.mean()
example_exp_cnt_avg_hum_range

# COMMAND ----------

#use daily_stdev fxn, recall that it returns daily_stdev as a df.  as a df. 
daily_st_dev(control_cnt,'container_placement')
example_cntrl_cnt_avg_hum_range = daily_stdev.humidity.mean()
example_cntrl_cnt_avg_hum_range

# COMMAND ----------

#so, experiment group had lower daily change in humidity. 
#now, graph devices in different locations. not parsyl colors but i want color contrast--parsyl colors don't contrast much at all. 
graph_different_placements(cargill_experiment)
graph_different_placements(cargill_control)

# COMMAND ----------

###Calculate Effect Size for difference in Avg Humidity Inside vs. Outside Liner###
#apply fxn
cargill_experiment['main_device_placement'] = cargill_raw['device_placement'].apply(lambda x: main_dev_placement(x))
cargill_experiment.head()

#use daily_stdev fxn, recall that it returns daily_stdev as a df. 
daily_st_dev(cargill_experiment,'main_device_placement')
#now, z-test the average daily range between the two main_device_placement groups. 
#need to get each into a list
inside_liner_daily_stdev =  daily_stdev[daily_stdev['main_device_placement'] == 'inside liner'].humidity.tolist()
inside_liner_daily_stdev = [x for x in inside_liner_daily_stdev if np.isnan(x) == False]
outside_liner_daily_stdev  = daily_stdev[daily_stdev['main_device_placement'] == 'outside liner'].humidity.tolist()
outside_liner_daily_stdev = [x for x in outside_liner_daily_stdev if np.isnan(x) == False]

# #now actually do z test
stat, p = weightstats.ztest(x1 = inside_liner_daily_stdev, x2 = outside_liner_daily_stdev)
p
#p is v significant, nice
#Get an effect size. first, get avg daily stdev
mean_stdev = daily_stdev.groupby('main_device_placement')['humidity'].mean().to_frame().reset_index()
inside_liner_avg_daily_stdev = mean_stdev[mean_stdev['main_device_placement'] == 'inside liner'].humidity.iloc[0]
outside_liner_avg_daily_stdev = mean_stdev[mean_stdev['main_device_placement'] == 'outside liner'].humidity.iloc[0]

# # #now, calculate percent difference
perc_diff = round(abs((outside_liner_avg_daily_stdev - inside_liner_avg_daily_stdev))/((outside_liner_avg_daily_stdev + inside_liner_avg_daily_stdev)/2)*100,2)
perc_diff
# #meaning, the outside-liner device experienced 85% higher daily range in humidity than inside-liner. 
print(f'The experiment device outside the liner experienced an average daily range in humidity of {outside_liner_avg_daily_stdev}, while the experiment devices inside the liner experienced an average daily range in humidity of {inside_liner_avg_daily_stdev}. The device outside the liner experienced {perc_diff}% higher average daily range in humidity than the devices inside the liner, and this difference is statistically significant (p = {p}).')

#add above info to ppt

# COMMAND ----------


