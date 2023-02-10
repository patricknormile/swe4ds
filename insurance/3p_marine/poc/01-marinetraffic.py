# Databricks notebook source
# MAGIC %md # Marine Traffic data
# MAGIC Help page: https://help.marinetraffic.com/hc/en-us

# COMMAND ----------

# MAGIC %md # Port Calls
# MAGIC Use to understand delays, average wait times at port.

# COMMAND ----------

import pandas as pd
import re
pd.set_option('display.max_columns', None)

with open("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/3pdata/marinetraffic/Parsyl_Port_Call_USLGB.txt","r") as f:
    data = f.readlines()

columns = ["MMSI", "SHIPNAME", "SHIP_ID", "TIMESTAMP_LT", "TIMESTAMP_UTC", "MOVE_TYPE", "TYPE_NAME", "PORT_ID", "PORT_NAME", "UNLOCODE"]
columns = [i.lower() for i in columns]

#Skip empty headerline and last row
data_split = [re.findall(r'"(.*?)"',i) for i in data[1:-1]]

df = pd.DataFrame(data=data_split,columns=columns)
print(df.shape)

# COMMAND ----------

df

# COMMAND ----------

df.port_name.value_counts()

# COMMAND ----------

df.type_name.value_counts()

# COMMAND ----------

print(f" Time range = {df.timestamp_utc.min()} - {df.timestamp_utc.max()}")

# COMMAND ----------

df.ship_id.value_counts()

# COMMAND ----------

df[df.type_name=='Container Ship'].ship_id.value_counts()

# COMMAND ----------

df[df.ship_id == '4594335']

# COMMAND ----------

# MAGIC %md ## General Observations
# MAGIC - There are a lot of different vessel types that could be container ships
# MAGIC - Looks like move_type = 0: arriving, 1: departing
# MAGIC - Need to separate out the coming and going if ships come / go multiple times. Depending on how I do it, this could be a very time intensive computation

# COMMAND ----------

# MAGIC %md ## Data Questions
# MAGIC - What does move_type mean? In / out of port?
# MAGIC - What about vessels sitting at anchorage outside of the port? Can we get that data as well?
# MAGIC - How are the ship types determined? Is there a good standard to identify ships that carry containers? For example, there's "container ship" but also "cargo/containership" and "cargo ship"

# COMMAND ----------

# MAGIC %md # Dwell Times

# COMMAND ----------

df['timestamp_utc'] = pd.to_datetime(df.timestamp_utc)
arrive = df[df.move_type == "0"].reset_index().rename(columns = {'index':'arrive_id'}).copy()
depart = df[df.move_type == "1"].reset_index().rename(columns = {'index':'depart_id'}).copy()
arrive_depart = arrive[arrive.ship_id.isin(depart.ship_id.tolist())].copy()

# COMMAND ----------

print(arrive_depart.shape)

# COMMAND ----------

n_trips = arrive_depart[['shipname','ship_id']].groupby("ship_id").count().rename(columns={"shipname":"n_arrivals"}).reset_index()
n_trips.n_arrivals.hist()

# COMMAND ----------

df_dwell = arrive.merge(depart, on='ship_id', how='inner', suffixes=('_arrive','_depart'))
df_dwell = df_dwell[df_dwell.timestamp_utc_arrive < df_dwell.timestamp_utc_depart].copy()
df_dwell['dwell'] = df_dwell.timestamp_utc_depart - df_dwell.timestamp_utc_arrive
df_dwell = df_dwell.sort_values(by=['dwell']).drop_duplicates(subset=['ship_id','arrive_id'],keep='first')

# COMMAND ----------

df_dwell

# COMMAND ----------

df_dwell[df_dwell.ship_id=='6363511'].sort_values(by='timestamp_utc_arrive')

# COMMAND ----------

import numpy as np
import matplotlib.pyplot as plt
df_dwell['dwell_hr'] = df_dwell.dwell.apply(lambda x: x/np.timedelta64(1, 'h'))
fig,ax = plt.subplots(figsize=(20,20))
df_dwell[['dwell_hr','type_name_arrive']].hist(column='dwell_hr',by='type_name_arrive',ax=ax,bins=20,grid=False)

# COMMAND ----------

df_dwell.dwell.apply(lambda x: x/np.timedelta64(1, 'h')).describe()

# COMMAND ----------

df_dwell.type_name_arrive.value_counts()

# COMMAND ----------

containers = ['Container Ship','Bulk Carrier','General Cargo','Cargo/Containership']
df_container = df_dwell[df_dwell.type_name_arrive.isin(containers)].copy()
#Overall dwell
print(df_container.dwell_hr.describe())
df_container.dwell_hr.hist(bins=20)

# COMMAND ----------

df_dwell.sample()

# COMMAND ----------

#Dwell per day of container ships
df_container['day'] = df_container.timestamp_utc_arrive.dt.date
dwell_daily = df_container[['day','dwell_hr']].groupby("day").median().reset_index()
dwell_daily.plot()

# COMMAND ----------

# MAGIC %md ## Observations
# MAGIC - I don't really see how just the in and out times at port can capture delays. It doesn't tell you anything about when the container is loaded. Couldn't the container be unloaded at the very beginning of the time period? What about ships hanging out at the anchorage for a long time before they get a berth?

# COMMAND ----------

# MAGIC %md # Route
# MAGIC Between Valparaiso and Long Beach. <br> 
# MAGIC MarineTraffic calculated the most common route between ports based on all ship movements. The theory is that we could then look at deviations from this route to see delays due to traffic or weather. We can also use some of the metadata associated with the routes as inputs to marine route risk models. <br>
# MAGIC Main metadata: Distance, passage through Suez or Panama canal.

# COMMAND ----------

with open("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/3pdata/marinetraffic/Parsyl_Route_between_Valparaiso_and_LGB.txt","r") as f:
    data = f.readlines()
    
data_split = [re.findall(r'"(.*?)"',i) for i in data[1:-1]]

columns = ['distance','panama','suez', 'path']
routes = pd.DataFrame(data=data_split,columns=columns)
routes['path'] = routes.path.apply(lambda i: re.findall(f'\((.*?)\)',i)[0])
routes['path'] = routes.path.apply(lambda i: i.split(','))
routes

# COMMAND ----------

def plot_route(route):
    route = [(i.strip().split(' ')) for i in route]
    print(route)
    long, lat = map(list, zip(*route))
    lat = list(map(float, lat))
    long = list(map(float, long))
    plt.plot(long,lat)
    plt.ylabel("Latitude")
    plt.xlabel("Longitude")

# COMMAND ----------

for i in routes.path.tolist():
    plot_route(i)
plt.show()

# COMMAND ----------

routes.iloc[0].path

# COMMAND ----------

# MAGIC %md # Berth Calls

# COMMAND ----------

with open("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/3pdata/marinetraffic/Parsyl_Berth_Call_USLGB.txt","r") as f:
    data = f.readlines()

columns = ["SHIP_ID","MMSI", "IMO","DOCK_TIMESTAMP_LT", "DOCK_TIMESTAMP_UTC", "DOCK_TIMESTAMP_OFFSET","UNDOCK_TIMESTAMP_LT", "UNDOCK_TIMESTAMP_UTC", "UNDOCK_TIMESTAMP_OFFSET", "SHIPNAME", "TYPE_NAME", "DWT", "GRT", "FLAG", "YEAR_BUILT",
           "BERTH_ID","BERTH_NAME","TERMINAL_ID","TERMINAL_NAME","PORT_ID", "PORT_NAME", "UNLOCODE","COUNTRY_CODE","DESTINATION_ID","DESTINATION"]
columns = [i.lower() for i in columns]

#Skip empty headerline and last row
data_split = [re.findall(r'"(.*?)"',i) for i in data[2:-1]]

berth = pd.DataFrame(data=data_split,columns=columns)
print(berth.shape)

# COMMAND ----------

berth.head(10)

# COMMAND ----------

# MAGIC %md ## Time moving through port
# MAGIC Compare port times with berth times to see ship movement through the port

# COMMAND ----------

df_dock = df_dwell.merge(berth, on =['ship_id'], how='left')
df_dock['dock_timestamp_utc'] = pd.to_datetime(df_dock.dock_timestamp_utc)
df_dock['undock_timestamp_utc'] = pd.to_datetime(df_dock.undock_timestamp_utc)

df_dock = df_dock[(df_dock.timestamp_utc_arrive<df_dock.dock_timestamp_utc) & (df_dock.timestamp_utc_depart > df_dock.undock_timestamp_utc)].copy()

# COMMAND ----------

# MAGIC %md There can be multiple berths per port call. Presumably it's ships moving from one berth to another within the port.

# COMMAND ----------

df_dock[df_dock.duplicated(subset=['arrive_id','ship_id'],keep=False)]

# COMMAND ----------

min_dock = df_dock.groupby(['arrive_id','ship_id','timestamp_utc_arrive','timestamp_utc_depart']).min()[['dock_timestamp_utc']].reset_index()
max_dock = df_dock.groupby(['arrive_id','ship_id','timestamp_utc_arrive','timestamp_utc_depart']).max()[['undock_timestamp_utc']].reset_index()
n_berth = df_dock.groupby(['arrive_id','ship_id','timestamp_utc_arrive','timestamp_utc_depart']).count()[['berth_id']].reset_index().rename(columns={'berth_id':'n_berth'})
n_berth_unique = df_dock.groupby(['arrive_id','ship_id','timestamp_utc_arrive','timestamp_utc_depart']).nunique()[['berth_id']].reset_index().rename(columns={'berth_id':'n_berth_unique'})

df_dock_dedup = min_dock.merge(max_dock,on=['arrive_id','ship_id','timestamp_utc_arrive','timestamp_utc_depart'],how='left').merge(n_berth,on=['arrive_id','ship_id','timestamp_utc_arrive','timestamp_utc_depart'],how='left').merge(n_berth_unique,on=['arrive_id','ship_id','timestamp_utc_arrive','timestamp_utc_depart'],how='left')

# COMMAND ----------

df_dock_dedup['time_to_dock'] = df_dock_dedup.dock_timestamp_utc - df_dock_dedup.timestamp_utc_arrive
df_dock_dedup['time_at_dock'] = df_dock_dedup.undock_timestamp_utc - df_dock_dedup.dock_timestamp_utc
df_dock_dedup['time_from_dock'] = df_dock_dedup.timestamp_utc_depart - df_dock_dedup.undock_timestamp_utc

df_dock_dedup['time_to_dock_hr'] = df_dock_dedup.time_to_dock.apply(lambda x: x/np.timedelta64(1, 'h'))
df_dock_dedup['time_at_dock_hr'] = df_dock_dedup.time_at_dock.apply(lambda x: x/np.timedelta64(1, 'h'))
df_dock_dedup['time_from_dock_hr'] = df_dock_dedup.time_from_dock.apply(lambda x: x/np.timedelta64(1, 'h'))

# COMMAND ----------

assert df_dock_dedup[df_dock_dedup.duplicated(subset=['arrive_id','ship_id'],keep=False)].shape[0]==0

# COMMAND ----------

df_dock_dedup.time_to_dock_hr.hist(bins=20)

# COMMAND ----------

df_dock_dedup.time_at_dock_hr.hist(bins=20)

# COMMAND ----------

df_dock_dedup.time_from_dock_hr.hist(bins=20)

# COMMAND ----------

df_dock_dedup.n_berth.hist()

# COMMAND ----------

df_dock_dedup.n_berth_unique.hist()

# COMMAND ----------

#Instances where the ship is docking and redocking at the same berth without leaving port
multi_berth = df_dock_dedup[df_dock_dedup.n_berth != df_dock_dedup.n_berth_unique]
multi_berth

# COMMAND ----------

# They are all either rescue boats or tugs. Proably doing stuff around the harbor. Makes sense. Wouldn't expect to see this for container ships.
df_dock[df_dock.arrive_id.isin(multi_berth.arrive_id.tolist())].sort_values(by=['arrive_id','dock_timestamp_utc'])

# COMMAND ----------

# MAGIC %md # AIS

# COMMAND ----------

ais = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/3pdata/marinetraffic/SAL_4013_data.csv")
ais['timestamp'] = pd.to_datetime(ais.TIMESTAMP)

# COMMAND ----------

ais.head()

# COMMAND ----------

# MAGIC %md **Status** <br>
# MAGIC 0 = under way using engine<br>
# MAGIC 
# MAGIC 1 = at anchor<br>
# MAGIC 
# MAGIC 2 = not under command <br>
# MAGIC 
# MAGIC 3 = restricted maneuverability<br>
# MAGIC 
# MAGIC 4 = constrained by her draught<br>
# MAGIC 
# MAGIC 5 = moored<br>
# MAGIC 
# MAGIC 6 = aground <br>
# MAGIC 
# MAGIC 7 = engaged in fishing<br>
# MAGIC 
# MAGIC 8 = under way sailing<br>

# COMMAND ----------

ais.STATUS.value_counts()

# COMMAND ----------

ais.VESSEL_NAME.value_counts()

# COMMAND ----------

from shapely.geometry import Point
import geopandas as gpd
from geopandas import GeoDataFrame

#Define main route
geometry = [Point(xy) for xy in zip(ais['LON'], ais['LAT'])]
gdf = GeoDataFrame(ais[['LON','LAT']], geometry=geometry)   

#this is a simple map that goes with geopandas
world = gpd.read_file(gpd.datasets.get_path('naturalearth_lowres'))
ax = world.plot(figsize=(10,6))

#Expected routes
def plot_route(route,color,label):
    route = [(i.strip().split(' ')) for i in route]
    long, lat = map(list, zip(*route))
    lat = list(map(float, lat))
    long = list(map(float, long))
    geometry = [Point(xy) for xy in zip(long,lat)]
    gdf.plot(ax=ax, marker='o',  markersize=15, color=color, alpha=.5, label=label)
    
colors = ['blue','green']
for j,i in enumerate(routes.path.tolist()):
    plot_route(i,colors[j],f"Expected Route {j}")
    
#Actual route
gdf.plot(ax=ax, marker='o', color='red', markersize=1,label='Actual Route');

plt.xlim([-130,-60])
plt.ylim([-50,40])
plt.legend()
plt.show()

# COMMAND ----------

# MAGIC %md ## Speed

# COMMAND ----------

fig = plt.figure()
plot = plt.scatter(ais.LON,ais.LAT,c=ais.SPEED,cmap='coolwarm')
fig.colorbar(plot)
"""
#fig = plt.figure()
ax = world.plot(figsize=(10,10))
plot = gdf.plot(ax=ax, marker='o', c=ais.SPEED,cmap='coolwarm', markersize=1,legend=True)
#plt.colorbar(plot, ax=ax)
plt.xlim([-130,-60])
plt.ylim([-50,40])
#plt.legend()
plt.show()"""

# COMMAND ----------

#fig,ax = plt.subplots()
ais.plot(x='timestamp',y='SPEED',kind='scatter')
plt.xticks(rotation=45)

# COMMAND ----------

ais[ais.STATUS==0].plot(x='timestamp',y='SPEED',kind='scatter')
plt.xticks(rotation=45)

# COMMAND ----------

# MAGIC %md There is a lot of variation in the vessel speed, even when the ship is listed as underway. A lot of the major drops seem to be when the ship was manuevering into at anchor around the northern coast of South America. I wonder why that is. This does demonstrate some of the complexity of using ship movements to understand delays. Could they be anchoring because that's what they always do, are they waiting for good weather for the more open water part of their crossing, or are they waiting because there's a delay at port?

# COMMAND ----------

# 0 = under way using engine<br>
# 1 = at anchor<br>
# 2 = not under command <br>
# 3 = restricted maneuverability<br>
# 4 = constrained by her draught<br>
# 5 = moored<br>
ais.plot(x='timestamp',y='STATUS',kind='scatter')
plt.xticks(rotation=45)

# COMMAND ----------

ais[ais.STATUS!=5].head(50)

# COMMAND ----------

def time_at_status(df):
    index = 0
    i = 0
    n = 0
    start = df.loc[i].timestamp
    stop = None
    blocks = []
    while i<df.shape[0]:
        #print(i, index)
        while (index == df.loc[i,'index']) and (i<df.shape[0]-1):
            #print(i, index)
            index += 1
            i += 1
            n += 1
        else:
            if i<df.shape[0]-1:
                if n == 0:
                    stop = df.loc[i].timestamp
                else:
                    stop = df.loc[i-1].timestamp
                blocks.append((start,stop))
                start = df.loc[i].timestamp
                
                i += 1
                index = df.loc[i,'index']
                n = 1
                
            else: 
                stop = df.loc[i].timestamp
                blocks.append((start,stop))
                return blocks
            
blocks_moored = time_at_status(ais[ais.STATUS==5].reset_index())
time_moored = [i[1] - i[0] for i in blocks_moored]
time_moored

# COMMAND ----------

blocks_anchor = time_at_status(ais[ais.STATUS==1].reset_index())
time_anchor = [i[1] - i[0] for i in blocks_anchor]
time_anchor

# COMMAND ----------

# MAGIC %md 
# MAGIC - There's probably a lot of additional richness that can be gotten from the status durations / type of statuses. Could construct features about time spent at anchor. This is actually a good justification for more granular AIS data. <br>
# MAGIC - Status = 5 moored would be caught by port calls so that's not important. <br>
# MAGIC - Status = 1 at anchor (could be waiting for a berth to open at the port). Some of these are < 1 day so would be missed with day granularity unless they happened to be at port during that time period. I should ask IHS about this. Obviously the ones on the ends outside of port could get caught, but what about the ones in the middle of the voyage?

# COMMAND ----------

# MAGIC %md ## Down sampling
# MAGIC IHS suggested sending us only 1 ship position per day to cut down on cost. Would this be granular enough?

# COMMAND ----------

ais.set_index("timestamp",inplace=True)

# COMMAND ----------

#Daily resample, using first from each day. This is similar to how IHS will do it. They are planning to take the closest to noon for each day.
ais_daily = ais.resample("D").first()
ais_daily.head()

# COMMAND ----------

ais_daily.reset_index().plot(x='timestamp',y='SPEED',kind='scatter')
plt.xticks(rotation=45)

# COMMAND ----------

geometry = [Point(xy) for xy in zip(ais_daily['LON'], ais_daily['LAT'])]
gdf = GeoDataFrame(ais_daily[['LON','LAT']], geometry=geometry)   

#this is a simple map that goes with geopandas
world = gpd.read_file(gpd.datasets.get_path('naturalearth_lowres'))
ax = world.plot(figsize=(10,6))

#Actual route
gdf.plot(ax=ax, marker='o', color='red', markersize=1,label='Actual Route');

plt.xlim([-130,-60])
plt.ylim([-50,40])
plt.legend()
plt.show()

# COMMAND ----------

# This function doesn't work for the down sampled data since we're now missing a lot of resolution and anchorages can't be measured by day increments.
blocks_anchor = time_at_status(ais_daily[ais_daily.STATUS==1].reset_index().reset_index())
time_anchor = [i[1] - i[0] for i in blocks_anchor]
time_anchor

# COMMAND ----------

ais_daily[ais_daily.STATUS==1]

# COMMAND ----------

# MAGIC %md - Downsampling to daily seems to work fine for route plotting and velocity changes. Still can see all of the funny business around the panama canal. 
# MAGIC - Works a bit differently for time spent at anchorage. Can do a count of # of anchorages (we capture all 6 times) but there would be a potential of missing smaller ones and we can't say anything about the duration unless it's longer than 1 day (e.g., the last one is > 1 day so we can see it).
# MAGIC   - This seems ok.. anchorages that last less than a day are less significant to the temperature / shelf life of the goods than big long anchorages.

# COMMAND ----------

# MAGIC %md ## Expected routes

# COMMAND ----------

#Expected routes
def plot_route(route,color,label):
    route = [(i.strip().split(' ')) for i in route]
    long, lat = map(list, zip(*route))
    lat = list(map(float, lat))
    long = list(map(float, long))
    geometry = [Point(xy) for xy in zip(long,lat)]
    gdf.plot(ax=world.plot(figsize=(10,10)), marker='o',  markersize=15, color=color, alpha=.5, label=label)
    
colors = ['blue','green']
for j,i in enumerate(routes.path.tolist()):
    plot_route(i,colors[j],f"Expected Route {j}")
    plt.xlim([-130,-60])
    plt.ylim([-50,40])
    plt.legend()
    plt.show()
    plt.show()

# COMMAND ----------

# MAGIC %md Why do all the routes have a weird jog near the panama canal?

# COMMAND ----------

# MAGIC %md ## Deviations from route

# COMMAND ----------

# MAGIC %md #Conclusions
# MAGIC - Port calls are very broad and only give information about how much time the vesel spent in port, but no granularity about what the vessel is doing where there. They could be used to calculate overall statistics for how long vessels spend in port as a proxy for delays. Although presumably time in port is somewhat regulated by the dock master and doesn't capture all of a ship's delay.
# MAGIC - Berth calls give us additional features including time moving through the port, time at berth, time moving from berth to exit port (when used in conjunction with port calls). These could be used to break down the delay metric into more granular subparts that could be significant in a port risk model.
# MAGIC - AIS movements: Show vessel position, speed, and status (moving, at anchorage, moored). Documentation online also implies that they could additionally provide draught. 
# MAGIC   - The vessel status could be used to track time vessel is spending waiting around at anchorage (either for weather to clear or to arrive at the best time for a berth to be open). Some of this could be gotten from anchorage calls, but some would be missed if it is mid journey and not in a designated anchorage.
# MAGIC   - Velocity (comparison to typical vessel or significant deviations from typical voyage velocity) could also be used to track ships slowing down because of congestion at the port ahead.
# MAGIC - Routes: Calculated by MarineTraffic as typical route taken by vessels between two ports. Includes flag for suez or panama. This could be derived ourselves fairly easily so possibly not that important to buy.
# MAGIC   - Could look for deviations from the route to see evidence of ships navigating around storms (therefore experiencing delays) or ships traveling in circles while waiting for a berth to open. 
# MAGIC   - This is probably redundant with the AIS data - can look at the overall time a trip takes and velocities of trip to capture both of these two effects. It would probably take a lot more computational work to capture any more specific behaviors.

# COMMAND ----------


