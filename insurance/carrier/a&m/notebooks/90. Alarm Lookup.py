# Databricks notebook source
# MAGIC %pip install tabula-py

# COMMAND ----------

# MAGIC %run "./A&M Config"

# COMMAND ----------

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
temp_alarms = [53,62,63]

# COMMAND ----------

alarm_ref = pd.read_csv(base_dbfs_modelpath + '/carrier_alarm_code_desc.csv')
alarm_ref.head()

# COMMAND ----------

heat_alarms_desc = alarm_ref[alarm_ref['AlarmCode'].isin(temp_alarms)][['AlarmCode','AlarmDescription','InterfaceType']]
heat_alarms_desc

# COMMAND ----------

mech_alarms_desc = alarm_ref[alarm_ref['AlarmCode'].isin(mech_fail_alarms)][['AlarmCode','AlarmDescription','InterfaceType']]
mech_alarms_desc

# COMMAND ----------

import tabula as tb
import re
file_path = base_dbfs_modelpath + '/Carrier_Alarm_Manual.pdf'
page_1 = tb.read_pdf(file_path, pages=7, area = (90,0, 450,800), 
            lattice=True)[0]
page_1

# COMMAND ----------

other_pages = [tb.read_pdf(file_path, pages=i, lattice=True)[0] for i in range(8, 26)]

# COMMAND ----------

alarm_manual_data = pd.concat([page_1] + other_pages, axis=0)
print(alarm_manual_data.shape[0])
alarm_manual_data = alarm_manual_data[~alarm_manual_data['Response'].isna()]
alarm_manual_data['Alarm'] = alarm_manual_data['Alarm'].astype(str)
alarm_manual_data = alarm_manual_data[alarm_manual_data['Alarm'].str.match('^\d{5}[*]??$')]
print(alarm_manual_data.shape[0])
alarm_manual_data['Alarm'] = alarm_manual_data['Alarm'].str.replace('*','').astype(int)

# COMMAND ----------

alarm_manual_data[alarm_manual_data['Alarm']==203].shape

# COMMAND ----------

data = []
for x in mech_fail_alarms : 
    rw = alarm_manual_data[alarm_manual_data['Alarm'] == x][['Description','Response','Action']]
    v = rw.values.reshape((-1,))
    if v.shape[0] == 0 : 
        if x == 204 : 
            v = ['Low Suction Pressure', 'Shut Down', 'Report and repair immediately']
        else : 
            v = ['not found', 'not found', 'not found']
        
    data.append((x, v[0], v[1], v[2]))
    print(f"Alarm {x} \tDescription: {v[0]}\tResponse: {v[1]} \tAction: {v[2]}")
    
data_df = pd.DataFrame(data, columns = ['Alarm','Description','Response','Action'])
data_df.to_csv(base_dbfs_modelpath + '/alarm_codes.csv')
def get_file_url_carrier(file) : 
    s0 = "https://dbc-52ae8aa6-0ea9.cloud.databricks.com/" 
    s1 = "files/shared_uploads/pnormile@parsyl.com/carrier_models/" + file
    s2 = "?o=817889694835938"
    return s0 + s1 + s2
print(get_file_url_carrier('alarm_codes.csv'))
