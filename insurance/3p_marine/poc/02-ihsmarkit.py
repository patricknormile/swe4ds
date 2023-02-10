# Databricks notebook source
# MAGIC %md # IHS Markit / S&P Global Data Sample

# COMMAND ----------

# MAGIC %pip install openpyxl
# MAGIC %pip install pyxlsb

# COMMAND ----------

# MAGIC %md # Port Calls

# COMMAND ----------

import pandas as pd
pd.options.display.max_columns=200
port_short = pd.read_excel("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/3pdata/marinetraffic/Historical_Movements_LA_Imports_from_Chile_Jan_2022.xlsx")
port_short

# COMMAND ----------

port = pd.read_csv('/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/3pdata/MovementData_1_14_Nov.CSV')
port['ArrivalDateFull'] = pd.to_datetime(port.ArrivalDateFull)
port['SailDateFull'] = pd.to_datetime(port.SailDateFull)
port.head()

# COMMAND ----------

port.ShipType.value_counts()

# COMMAND ----------

port.PortName.value_counts()[0:10]

# COMMAND ----------

# I believe this is C=port, A=anchorage, T=transit
port.MovementTypeCode.value_counts()

# COMMAND ----------

#Transits of all the various straights
port.Movementtype.value_counts()

# COMMAND ----------

port[port.MovementTypeCode=='A']

# COMMAND ----------

port[port.MovementTypeCode=='T']

# COMMAND ----------

port[port.ShipName=='NOGAMI'].sort_values(by='ArrivalDateFull')

# COMMAND ----------

# MAGIC %md Wow this movements data is insanely detailed! You can see the ship move from anchorage to port to next anchorage to next port to moving through a straight. Transit data is pretty unique

# COMMAND ----------

port_la = port[(port.MovementTypeCode=='C') & (port.PortName=='Long Beach')].copy()
anch_la = port[(port.MovementTypeCode=='A') & (port.AnchorageParentName=='Long Beach')].copy()
print(port_la.shape)
print(anch_la.shape)

# COMMAND ----------

anch_la

# COMMAND ----------

# MAGIC %md ## Transits
# MAGIC Look at one strait for an example. These are single points in time that indicate that they've entered the specific body of water. This way, we wont have to rely on AIS to add booleans for vessels moving through restricted waterways.

# COMMAND ----------

transit = port[port.Movementtype=='Transit Malacca Strait Singapore E'].copy()
transit.head()

# COMMAND ----------

# MAGIC %md # Berth Calls

# COMMAND ----------

berth = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/3pdata/202211230502_BerthCalls_01_14_Nov.CSV")
berth.DepartureDate = pd.to_datetime(berth.DepartureDate)
berth.ArrivalDate = pd.to_datetime(berth.ArrivalDate)
berth.head()

# COMMAND ----------

berth.FacilityType.value_counts()

# COMMAND ----------

berth.BerthType.value_counts()

# COMMAND ----------

berth_la = berth[berth.PortName=='Long Beach'].copy()
print(berth_la.shape)

# COMMAND ----------

berth_la.TerminalName.value_counts()

# COMMAND ----------

# MAGIC %md Facility Type and Berth Type are interesting additional features

# COMMAND ----------

all_port = (port_la
            .merge(berth_la,left_on=['LRNOIMOShipNo'], right_on=['IMOShipNoLRNO'],how='left', suffixes=['_port','_berth'])
            .merge(anch_la,on='LRNOIMOShipNo',how='left',suffixes=['_port','_anch'])
           )
#Remove duplicates for ships arriving and departing multiple times
all_port = all_port[(all_port.ArrivalDateFull_port<=all_port.ArrivalDate) & (all_port.SailDateFull_port>=all_port.DepartureDate)].copy()
print(all_port.shape)

# COMMAND ----------

assert all_port.drop_duplicates(subset=['LRNOIMOShipNo']).shape==all_port.shape
assert all_port.drop_duplicates(subset=['CallID_port']).shape==all_port.shape

# COMMAND ----------

all_port[['ShipName_port','ArrivalDateFull_port', 'SailDateFull_port',
       'ArrivalDraught_port', 'DepartureDraught_port', 'HoursinPort_port','TerminalName', 'BerthName','ArrivalDate', 'ArrivalDraught_berth',
       'DepartureDate', 'DepartureDraught_berth', 'MaximumDraught','ArrivalDateFull_anch', 'SailDateFull_anch', 'ArrivalDraught',
       'DepartureDraught', 'HoursinPort_anch']].head()

# COMMAND ----------

import numpy as np
all_port['HoursinBerth'] = (all_port.DepartureDate - all_port.ArrivalDate).apply(lambda x: x/np.timedelta64(1, 'h'))

# COMMAND ----------

all_port.HoursinPort_port.hist()

# COMMAND ----------

all_port.HoursinPort_anch.hist()

# COMMAND ----------

all_port.HoursinBerth.hist()

# COMMAND ----------

all_port.head()

# COMMAND ----------

all_port.ArrivalDateFull_port = pd.to_datetime(all_port.ArrivalDateFull_port)
all_port.SailDateFull_port = pd.to_datetime(all_port.SailDateFull_port)
all_port['hr_to_berth'] = (all_port.ArrivalDate - all_port.ArrivalDateFull_port).apply(lambda x: x/np.timedelta64(1, 'h'))
all_port['hr_from_berth'] = (all_port.SailDateFull_port - all_port.DepartureDate).apply(lambda x: x/np.timedelta64(1, 'h'))

# COMMAND ----------

all_port.hr_to_berth.hist()

# COMMAND ----------

all_port.hr_from_berth.hist()

# COMMAND ----------

# MAGIC %md These times to and from berth within the port seem more accurate than the ones shared by MarineTraffic. How is it taking vessels hours to navigate the port in their dataset? Although I also find the large spike at 0 in hr_to_berth suspicious here. Seems like crews are not reporting the time difference, probably because they are sailing right in and are busy docking.

# COMMAND ----------

# MAGIC %md ## Draughts
# MAGIC You can see a fair amount of change but there's no additional granularity here while the vessel is in the berth.
# MAGIC <br> 
# MAGIC From the IHS team: Where you see a difference in the arrival draught and departure draught the crew have clearly updated the draught information before departing. Where arrival and departure draught is the same then use the arrival draught from the next port of call as the departure draught for  current port.

# COMMAND ----------

all_port['change_in_draught'] = all_port.DepartureDraught_berth - all_port.ArrivalDraught_berth
all_port.change_in_draught.hist()

# COMMAND ----------

no_change = all_port[all_port.change_in_draught==0].copy()
print(no_change.shape)
next_port = port[(port.MovementTypeCode=='C') & (port.LRNOIMOShipNo.isin(no_change.LRNOIMOShipNo.tolist()))].copy()
next_port = next_port.merge(no_change,left_on=['LRNOIMOShipNo','PortName'],right_on=['LRNOIMOShipNo','Destination_port'])
next_port[['ArrivalDraught_x','ArrivalDraught_berth','DepartureDraught_berth']]

# COMMAND ----------

# MAGIC %md This is generally not a big problem. Here's an example where what they're saying is true - the draught was still at 10.1 when the ship left berth but when it arrived at the next port it's at 10.9

# COMMAND ----------



# COMMAND ----------

# MAGIC %md # AIS
# MAGIC They provided a once a day resolution for AIS. 

# COMMAND ----------

ais = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/3pdata/CHData_01_14_Nov.txt",delimiter='\t')
ais.MovementDateTime = pd.to_datetime(ais.MovementDateTime)
ais.head()

# COMMAND ----------

ais.MoveStatus.value_counts()

# COMMAND ----------

# MAGIC %md This data has dimensions of the ship in it. Could be interesting features.

# COMMAND ----------

port[port.ShipName=='CARPATHIA'].sort_values(by=['ArrivalDateFull'])

# COMMAND ----------

ais[ais.ShipName=='CARPATHIA']

# COMMAND ----------

# MAGIC %md # BOL

# COMMAND ----------

bol = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/3pdata/marinetraffic/PIERS_US_BOL_Imports_HS_08_01_01_2022.csv")
bol

# COMMAND ----------

bol.columns.tolist()

# COMMAND ----------

# MAGIC %md # Port Performance

# COMMAND ----------

perf = pd.read_excel("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/3pdata/PortPERF_Sample1.xlsb", engine='pyxlsb')
perf.head()

# COMMAND ----------

# MAGIC %md Arrival_Hours, Start, Finish, Sail_to_Departure give gross performance metrics of how time is spent in each port. Arrival_hours is mostly customs time, start and finish are time spend loading / unloading. Sail_to_departure is finishing paperwork, undocking, and leaving port. <br>
# MAGIC Data is only available at this granularity. Reported by the port themselves. So can't be broken down into specific vessel types or commodity.

# COMMAND ----------



# COMMAND ----------

# MAGIC %md # Data Questions 11/10/2022
# MAGIC - ship movements: What is this sample? It seems like a few port calls and that's it. I'd like berth calls, the ones that show the changing draught of the ship.
# MAGIC - List of what types of ships are contained within the designation "container ship"? E.g., in the past we've found that some of our ships are classified as RO/RO, would those be included?
# MAGIC - AIS: Daily should be sufficient. Can I get a small sample of data so I can make sure it looks how I expect?
# MAGIC - More info about transit calls. What's the schema?
# MAGIC - BOL: I like that it has the various heirarchy of HS code. That's convenient. 
# MAGIC   - Also like the reefer, is containerized, commodity group, value  pieces.

# COMMAND ----------

# MAGIC %md # Questions 11/23/22
# MAGIC - Berth draughts that show the customs, unloading, reloading, post-loading process?
# MAGIC   - A: Available in the port performance dashboard. Provided a sample for us. Analysis above.
# MAGIC - What are the COM4 and COM7 columns in the bills of lading?
# MAGIC   - A: historical categorization developed by Piers. Now they recommend we use the HTS codes

# COMMAND ----------

# MAGIC %md # Conclusions
# MAGIC Usefulness of port calls, berth calls, and AIS data is the same as for <a href="$./01-marinetraffic">marinetraffic</a> with these additions:
# MAGIC - AIS has additional information about the size of the ship.
# MAGIC - Port calls are easier to deal with than MarineTraffics because they have already been combined into arrival and departure. 
# MAGIC - Berth calls have draught but they aren't very useful. Depends on the crew updating in AIS which they sometimes forget to do until after they leave the port. If that's the case, can fill in the draught with the draught at the next port.
# MAGIC - Berth calls have additional data about the terminal, type of berth, size of berth.
# MAGIC - We can also purchase port level statistics with average times spent on pre-unload, unloading, loading, post-load. Also can see crane activity times. 
# MAGIC - Transit calls are included with port and anchorage calls. They are point in time measurements of vessels entering straits or canals. Can be used to add a boolean for vessels traveling through these especially congested locations that likely require lower speeds.
# MAGIC - Voyage distance probably isn't necessary. I think we can calculate this ourselves from AIS data. Also only available via API so less interesting to me.

# COMMAND ----------

# MAGIC %md # Examples to share
# MAGIC Create some example visuals / statistics to share with ELT

# COMMAND ----------

#Delays are a combination of average time in port and vessels slowing down along their route.
#Compare times in port between all the ports in the world. 
ports = port[(port.MovementTypeCode=='C')].copy()
anchs = port[(port.MovementTypeCode=='A')].copy()
all_port = (ports
            .merge(berth,left_on=['LRNOIMOShipNo','PortID'], right_on=['IMOShipNoLRNO','PortID'],how='left', suffixes=['_port','_berth'])
            .merge(anchs,on='LRNOIMOShipNo',how='left',suffixes=['_port','_anch'])
           )
#Remove duplicates for ships arriving and departing multiple times
#Also remove anchorages after leaving port. We're mostly concerned with vessels waiting at anchorage before port
#Assume ship moves from anchorage to port within 1 day. Otherwise it's a different time at anchorage
all_port = all_port[(all_port.ArrivalDateFull_port<=all_port.ArrivalDate) & (all_port.SailDateFull_port>=all_port.DepartureDate) & (all_port.ArrivalDateFull_anch<all_port.ArrivalDateFull_port) & ((all_port.ArrivalDateFull_port - all_port.SailDateFull_anch).dt.days<1)].copy()

#If there are duplicates in port-berth id, it's because there are several anchorages within 1 day of the port / berth call. Select the most recent one.
all_port = all_port.sort_values(by=['ArrivalDateFull_anch'],ascending=False).drop_duplicates(subset=['CallID_port','CallingID'],keep='first')
print(all_port.shape)

#Duplicates in port id are because vessels are moving berths within the port. Aggregate and count how many time they move berth. Overall, we'll consider the entire time they're in berths to be the time in berth (even if they're moving berths). What really matters is how quickly vessels are getting into port, unloading, and getting back out there.
dedup = all_port.drop_duplicates(subset=['CallID_port'],keep='first')[['CallID_port', 'LRNOIMOShipNo', 'ShipName_port', 'ShipType_port',
       'MovementTypeCode_port', 'Country_port', 'PortID_port', 'PortName_port',
       'PortGeoID_port', 'ZoneName_port', 'PortLatitudeDecimal_port',
       'PortLongitudeDecimal_port', 'AnchorageParentID_port',
       'AnchorageParentName_port', 'ArrivalDateFull_port', 'SailDateFull_port',
       'ArrivalDraught_port', 'DepartureDraught_port', 'HoursinPort_port',
       'Destination_port', 'ETA_port', 'Movementtype_port', 'CallID_anch', 'ShipName', 'ShipType_anch',
       'MovementTypeCode_anch', 'Country', 'PortID_anch', 'PortName',
       'PortGeoID_anch', 'ZoneName_anch', 'PortLatitudeDecimal_anch',
       'PortLongitudeDecimal_anch', 'AnchorageParentID_anch',
       'AnchorageParentName_anch', 'ArrivalDateFull_anch', 'SailDateFull_anch',
       'ArrivalDraught', 'DepartureDraught', 'HoursinPort_anch',
       'Destination_anch', 'ETA_anch', 'Movementtype_anch']]
arrival = all_port[['CallID_port','ArrivalDate']].groupby("CallID_port").min().reset_index()
depart = all_port[['CallID_port','DepartureDate']].groupby("CallID_port").max().reset_index()
n_berth =  all_port[['CallID_port','BerthID']].groupby("CallID_port").count().reset_index()
ports_dedup = (dedup
               .merge(arrival,how='inner', on='CallID_port')
               .merge(depart,how='inner', on='CallID_port')
               .merge(n_berth, how='inner',  on='CallID_port')
               .rename(columns={"BerthID":'n_berth'})
              )
assert ports_dedup.drop_duplicates(subset=['CallID_port']).shape == ports_dedup.shape
ports_dedup

# COMMAND ----------

# Dwell times
ports_dedup['HoursinBerth'] = (ports_dedup.DepartureDate - ports_dedup.ArrivalDate).apply(lambda x: x/np.timedelta64(1, 'h'))
ports_dedup['HourstoBerth'] = (ports_dedup.ArrivalDate - ports_dedup.ArrivalDateFull_port).apply(lambda x: x/np.timedelta64(1, 'h'))
ports_dedup['HoursfromBerth'] = (ports_dedup.SailDateFull_port - ports_dedup.DepartureDate).apply(lambda x: x/np.timedelta64(1, 'h'))

#Total time in anchorage and port. 
ports_dedup['TotalTime'] = (ports_dedup.SailDateFull_port - ports_dedup.ArrivalDateFull_anch).apply(lambda x: x/np.timedelta64(1, 'h'))
#If no anchorage, just time in port
ports_dedup.loc[ports_dedup.CallID_anch.isna(),'TotalTime'] = ports_dedup.loc[ports_dedup.CallID_anch.isna(), 'HoursinPort_port']

# COMMAND ----------

#Calculate averages for each port
ports_grouped = ports_dedup.groupby('PortName_port').median().reset_index()
#Add in country for each port
ports_grouped = ports_grouped.merge(ports[['PortName','Country']].drop_duplicates(subset=['PortName']), left_on='PortName_port', right_on='PortName')
ports_grouped.TotalTime.hist()

# COMMAND ----------

print(f"Median hours in all ports = {ports_dedup.TotalTime.median()}")
print(f"Std dev hours in all ports = {ports_dedup.TotalTime.std()}")
print(f"Median time to berth = {ports_dedup.HourstoBerth.median()}")
print(f"Median time in berth = {ports_dedup.HoursinBerth.median()}")
print(f"Median time from berth = {ports_dedup.HoursfromBerth.median()}")

# COMMAND ----------

# Top 5 slowest ports:
ports_grouped.sort_values(by=['TotalTime'],ascending=False)[['PortName_port','Country','HoursinPort_port', 'HoursinPort_anch', 'n_berth', 'HoursinBerth', 'TotalTime',
       'HourstoBerth', 'HoursfromBerth']].head(5)

# COMMAND ----------

# 5 Fastest ports
ports_grouped.sort_values(by=['TotalTime'])[['PortName_port','Country','HoursinPort_port', 'HoursinPort_anch', 'n_berth', 'HoursinBerth', 'TotalTime',
       'HourstoBerth', 'HoursfromBerth']].head(5)

# COMMAND ----------

# MAGIC %md In general, ports with long times are many hours in berth, as well as many hours in anchorage.

# COMMAND ----------

import matplotlib
import matplotlib.pyplot as plt
parsyl_blue = '#29ACF0'
dark_navy = '#063554'
charcoal_blue = '#42718D'
goldenrod = '#FCD873'
colors = [parsyl_blue,dark_navy,charcoal_blue,goldenrod]
matplotlib.rcParams['axes.prop_cycle'] = matplotlib.cycler(color=colors) 

# COMMAND ----------

fig,ax = plt.subplots()
ports_grouped.HoursinPort_anch.hist(bins=50, figsize=(10,5),ax=ax, label='Anchorage')
ports_grouped.TotalTime.hist(bins=50,ax=ax, label='Total')
ports_grouped.HoursinBerth.hist(bins=50, ax=ax, label = 'Berth')
ax.set_title('Average Port Processesing Times')
ax.set_xlabel('Hours')
ax.set_ylabel('Number of Ports')
ax.legend()

# COMMAND ----------

#Look at average velocities going to port
ais_underway = ais[ais.MoveStatus=='Under way using engine']
avg_vel_vessel = ais_underway[['DestinationTidied','MMSI','Speed']].groupby(['DestinationTidied','MMSI']).median().reset_index()
n_points = ais_underway[['DestinationTidied','MMSI','MovementID']].groupby(['DestinationTidied','MMSI']).count().reset_index().rename(columns={'MovementID':'n_movements'})
avg_vel_vessel = avg_vel_vessel.merge(n_points,on=['DestinationTidied','MMSI'])
#Restrict to more than a few days of movement to the port to make sure we're capturing vessels that have to hear about the port delays while underway and so that the medians are true medians and not just based on 1 data point.
avg_vel_vessel = avg_vel_vessel[avg_vel_vessel.n_movements>5].copy()

n_vessel = avg_vel_vessel.groupby("DestinationTidied").count().reset_index().rename(columns={"MMSI":'n_vessel'})[['n_vessel','DestinationTidied']]
avg_vel = avg_vel_vessel.groupby("DestinationTidied").median().reset_index()[['Speed','DestinationTidied']]
std_vel = avg_vel_vessel.groupby("DestinationTidied").std().reset_index().rename(columns={"Speed":"std_speed"})[['std_speed','DestinationTidied']]
ais_port = n_vessel.merge(avg_vel, on='DestinationTidied').merge(std_vel, on='DestinationTidied')

# COMMAND ----------

ais_port[ais_port.n_vessel>10].sort_values(by='std_speed',ascending=False)[0:10]

# COMMAND ----------

#Identify vessels that are 3 sigma below the average speed
avg_vel_vessel = avg_vel_vessel.merge(ais_port,on='DestinationTidied',suffixes=['','_port'])
avg_vel_vessel[avg_vel_vessel.Speed<(avg_vel_vessel.Speed_port - 3*avg_vel_vessel.std_speed)]

# COMMAND ----------

ais[(ais.MMSI==229607000) & (ais.DestinationTidied=='Singapore') & (ais.MoveStatus=='Under way using engine')].plot.scatter(y='Speed',x='MovementDateTime')

# COMMAND ----------

ais[(ais.MMSI==563090500) & (ais.DestinationTidied=='Yokohama') & (ais.MoveStatus=='Under way using engine')].plot.scatter(y='Speed',x='MovementDateTime')

# COMMAND ----------

ais[(ais.MMSI==255803470) & (ais.DestinationTidied=='Santos') & (ais.MoveStatus=='Under way using engine')].plot.scatter(y='Speed',x='MovementDateTime')

# COMMAND ----------

# MAGIC %md Will need a lot more work for the actual project but it's safe to say that there's reasonable evidence here that ships do slow down much below average sometimes. Possibly due to delays at port?

# COMMAND ----------

# MAGIC %md # RO-RO vs Containership

# COMMAND ----------

ports_dedup['type'] = None
ports_dedup.loc[ports_dedup.ShipType_port.isin(['Landing Craft',
 'Ro-Ro Cargo Ship',
 'Vehicles Carrier',
 'Rail Vehicles Carrier']), 'type']='RO/RO'
ports_dedup.loc[ports_dedup.ShipType_port.isin(['Container Ship (Fully Cellular)',
 'Container/Ro-Ro Cargo Ship',
 'Passenger/Container Ship',
 'Container Ship (Fully Cellular/Ro-Ro Facility)']), 'type']='container'
                   

# COMMAND ----------

fig,ax = plt.subplots(figsize=(8,5))
ports_dedup[ports_dedup.type=='container'].HoursinBerth.hist(bins=20, ax=ax,label='Container')
ports_dedup[ports_dedup.type=='RO/RO'].HoursinBerth.hist(bins=20, ax=ax,label='RO/RO')

ax.set_xlabel('Time in Berth (hrs)')
ax.set_ylabel('# of ships')
ax.legend()
ax.set_xlim([0,150])

# COMMAND ----------

from scipy.stats import ks_2samp
ks_2samp(ports_dedup.loc[ports_dedup.type=='RO/RO','HoursinBerth'],ports_dedup.loc[ports_dedup.type=='container','HoursinBerth'])

# COMMAND ----------

ports_dedup[ports_dedup.type=='RO/RO'].HoursinBerth.describe()

# COMMAND ----------

ports_dedup[ports_dedup.type=='container'].HoursinBerth.describe()

# COMMAND ----------


