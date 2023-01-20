# Databricks notebook source
# MAGIC %md
# MAGIC Notes
# MAGIC * Goal is to get 2 simple, compelling slides answering "what's the value of the data?" for executives.
# MAGIC * They are interested in shelf life lost, excursions, and patterns thereof.
# MAGIC * fresh, air shipments:
# MAGIC   * Origin=San Pedro Sula Honduras & destination=MIT
# MAGIC   * Origin=Mexico
# MAGIC * Shipments prior to March 11, 2022 have faulty start delay. Should chop off first hour for those.
# MAGIC * Frozen sea shipments:
# MAGIC   * Destination=Lineage Medley FL
# MAGIC   * Origin=Indonesia
# MAGIC
# MAGIC ---
# MAGIC * SLL wasn't calculated so need to grab time series and calculate it

# COMMAND ----------

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import pearsonr


parsyl_blue = '#29ACF0'
dark_navy = '#063554'
charcoal_blue = '#42718D'
goldenrod = '#FCD873'

def apply_SLL_formula(ser, time_interval=10): #time_interval should be in minutes
    #https://github.com/parsyl/data-science/blob/master/helper_funs/shelf_life_lost.py
    return(ser.apply(lambda x: ((1+(.1*x))**2)*(time_interval/(60*24))).sum())

# COMMAND ----------

# ### get data -- or just read in saved pickles below ###

# # get relevant shipment level data
# ship_sql = spark.sql('''
# select s.id, s.name, s.goods, s.goods_category, s.shelf_life_lost
#      , s.start_date_time, s.end_date_time
#      , s.origin, s.origin_country, s.destination, s.destination_country
#      , sd.device_id
# from parsyl.prod_silver.shipment s
# join parsyl.prod_silver.company c
#   on c.id = s.company_id
# join parsyl.prod_silver.shipment_device sd
#   on sd.shipment_id = s.id
# where c.name like "%Regal%"
# ''')
# ships_df = ship_sql.toPandas()
# display(ships_df)


# # get time series data for relevant shipments
# ts_sql = spark.sql('''
# select sd.device_id, temperature, recorded_at, s.id, s.start_date_time, s.end_date_time
# from parsyl.prod_silver.shipment s
# join parsyl.prod_silver.company c
#   on c.id = s.company_id
# join parsyl.prod_silver.shipment_device sd
#   on sd.shipment_id = s.id
# join parsyl.prod_silver.device_data dd
#   on dd.device_id = sd.device_id
# where c.name like "%Regal%"
# and year_month > '2021-6' -- this is when their shipments started
# and recorded_at < s.end_date_time -- only grab device data during the shipment
# and recorded_at > s.start_date_time
# ''')
# ts_df = ts_sql.toPandas()
# display(ts_df)

# ts_df.to_pickle('/dbfs/FileStore/shared_uploads/mcantrell@parsyl.com/regal_springs/ts_df.p')
# ships_df.to_pickle('/dbfs/FileStore/shared_uploads/mcantrell@parsyl.com/regal_springs/ships_df.p')

# COMMAND ----------

ts_df = pd.read_pickle('/dbfs/FileStore/shared_uploads/mcantrell@parsyl.com/regal_springs/ts_df.p')
ships_df = pd.read_pickle('/dbfs/FileStore/shared_uploads/mcantrell@parsyl.com/regal_springs/ships_df.p')

# COMMAND ----------

ts_df.head()

# COMMAND ----------

print(ships_df.id.nunique(), ' unique shipments')
ships_df.head()

# COMMAND ----------

# calculate shipment duration
duration = (ts_df.groupby('id').end_date_time.max()-ts_df.groupby('id').start_date_time.min()).reset_index().rename(columns={0:'duration'})
print(duration.duration.describe())
#this checks out with most shipments being Honduras --> MIT, and most of those being about 1 day (spot checking the webapp)
# at least one very long shipment

# add shipment duration
ts_df = pd.merge(ts_df, duration, on='id')
ships_df = pd.merge(ships_df, duration, on='id')

# COMMAND ----------

# investigate start time issues
from datetime import date
print((ships_df.start_date_time.apply(lambda x: x.date()) < date(2022, 3, 11)).mean())
# about 60% of the shipments should have a start time issue
# will just chop off first hour for all shipments for simplicity, knowing this is undesired in some cases
# todo to impprove: only chop first hour off for shipments prior to march 11.

# COMMAND ----------

def truncate_rows_per_shipment(df, n_rows):
    '''
    Given a pandas dataframe with shipment id 'id' and device_id 'device_id', remove the first n_rows
    of each shipment sorted by time.
    '''
    df = df.groupby(['id', 'device_id'], as_index=False).apply(lambda x: x[n_rows:]).sort_values(['id', 'device_id', 'date_time'])
    return(df)

# COMMAND ----------

#a little exploration to show that the function above is doing what we expect
ts_df.sort_values(['id', 'device_id', 'date_time'], inplace=True)
display(ts_df.head(10))
print(len(ts_df), ' total rows before truncating start times')
print(len(ts_df[['id', 'device_id']].drop_duplicates()), ' unique id, devic_id pairs')

# COMMAND ----------

ts_df = truncate_rows_per_shipment(ts_df, 6)
print(len(ts_df))

# COMMAND ----------

#original row count - removed rows - new rows should be 0
print(100587 - (6*213) - 99310) # close enough to doing what i expected

# COMMAND ----------

# begin subsetting on fresh fish
print(ships_df.groupby(['origin', 'destination']).size())
# Basically only one of the fresh fish routes is available currently.
# There is 1 shipment from Mexico which is fresh, but it's just 1, so exclude it for simplicity

SP_MIT_ships = ships_df[(ships_df.origin == 'San Pedro Sula, Honduras') & (ships_df.destination == 'MIT- Miami International')]
SP_MIT_devices = SP_MIT_ships.device_id.unique()
SP_MIT_ts = ts_df[ts_df.device_id.isin(SP_MIT_devices)]
SP_MIT_ts.shape

# COMMAND ----------

#calculate SLL
SP_MIT_SLL = SP_MIT_ts.groupby(['id', 'device_id']).temperature.apply(apply_SLL_formula).reset_index().rename(columns = {'temperature': 'SLL'})
SP_MIT_ships = pd.merge(SP_MIT_ships, SP_MIT_SLL, on=['id', 'device_id'])
#describe SLL
SP_MIT_ships.SLL.describe()

# COMMAND ----------

# check out on webapp what's up with the outliers
SP_MIT_ships.sort_values('SLL')

# COMMAND ----------

#add duration in days
SP_MIT_ships['duration_days'] = SP_MIT_ships.duration.apply(lambda x: x.total_seconds()/(60*60*24))

#remove artificially long shipments & those rows with a device on the outside of the packaging
bad_shipment_ids = SP_MIT_ships[(SP_MIT_ships.SLL > 20) | (SP_MIT_ships.duration_days > 10)].id

SP_MIT_ships = SP_MIT_ships[~SP_MIT_ships.id.isin(bad_shipment_ids)]
SP_MIT_ships = SP_MIT_ships[~((SP_MIT_ships.id == '68d6f416-6062-4b73-913c-2100d6885226') \
                              & (SP_MIT_ships.device_id == '62181944'))]
SP_MIT_ships = SP_MIT_ships[~((SP_MIT_ships.id == 'a987189e-d25b-4b96-b0b9-4031010555cd') \
                              & (SP_MIT_ships.device_id == '62236623'))]
SP_MIT_ships = SP_MIT_ships[~((SP_MIT_ships.id == '8b311078-b8dd-4094-9a61-c333cc848c84') \
                              & (SP_MIT_ships.device_id == '6220f722'))]

SP_MIT_ships.sort_values('SLL')

# COMMAND ----------

def make_histo(df, xlabel, title, filepath):
    fig, ax = plt.subplots(figsize = (6,4))

    # Plot
        # Plot histogram
    df.plot(kind = "hist", density = True, alpha = 0.65, bins = 15
           , color=parsyl_blue) # change density to true, because KDE uses density
        # Plot KDE
    df.plot(kind = "kde", color=goldenrod)

        # Quantile lines
    quant_80, quant_95 = df.quantile(0.80), df.quantile(0.95)
    quants = [quant_80, 0.8, 0.46], [quant_95, 0.6, 0.56]
    for i in quants:
        ax.axvline(i[0], alpha = i[1], ymax = i[2], linestyle = ":"
                  , color=dark_navy)


    # X
    ax.set_xlabel(xlabel)
        # Limit x range to 0-7
    x_start, x_end = 0, 7
    ax.set_xlim(x_start, x_end)

    # Y
    ax.set_ylim(0, 1)
    ax.set_yticklabels([])
    ax.set_ylabel("")

    # Annotations
    ax.text(quant_80-.13, 0.47, "80th", size = 11, alpha = 0.85)
    ax.text(quant_95-.25, 0.57, "95th Percentile", size = 10, alpha =.8)

    # Overall
    ax.grid(False)
    ax.set_title(title, size = 17, pad = 10)

        # Remove ticks and spines
    ax.tick_params(left = False, bottom = False)
    for ax, spine in ax.spines.items():
        spine.set_visible(False)

    plt.savefig(filepath, bbox_inches='tight')
    plt.show()


# COMMAND ----------

make_histo(df=SP_MIT_ships.SLL
           , xlabel="Shelf Life Lost (days)"
           , title="Shelf Life Lost: San Pedro --> MIT"
           ,filepath = '/dbfs/FileStore/shared_uploads/mcantrell@parsyl.com/regal_springs/SLL_histo.png')

# COMMAND ----------

x=SP_MIT_ships.SLL
y=SP_MIT_ships.duration_days
m, b = np.polyfit(x, y, 1)

R2, p = pearsonr(x,y)
print(R2)
print(p)


SP_MIT_ships.plot.scatter(x='SLL', y='duration_days', color=parsyl_blue)
plt.xlabel('Shelf Life Lost (days)')
plt.ylabel('Shipment Duration (days)')
plt.axvline(x=3, color=dark_navy, ls='--', alpha=0.6)
plt.axhline(y=2, color=dark_navy, ls='--', alpha=0.6)
plt.title('Shelf Life Lost & Duration Are Highly Correlated'
#           + ': ' + str(round(R2,2))
         )
#best fit line
plt.plot(x, m*x + b, color=goldenrod, alpha=0.5)

#save
filepath='/dbfs/FileStore/shared_uploads/mcantrell@parsyl.com/regal_springs/SLL_duration.png'
plt.savefig(filepath, bbox_inches='tight')



# COMMAND ----------

#show the below graphs on the webapp. the first two have AWB so can overlay segments.
#dd=2.5, 5=SLL is https://app.parsyl.com/report/shipments/v3/b2f28269-c9cb-4ed2-b6f4-2b79dfdf698e
#dd=2.75, 4.75=SLL is https://app.parsyl.com/report/shipments/v3/01b24bc5-4f11-44c7-b466-c4da5c460081
#highest SLL in diagram is https://app.parsyl.com/report/shipments/v3/b75ebe27-bea2-471c-b66f-a64a269cae58

#also grab a webapp visual with the device inside and outside packaging to show them
#inside/outisde https://app.parsyl.com/report/shipments/v3/a987189e-d25b-4b96-b0b9-4031010555cd
#inside/outisde https://app.parsyl.com/report/shipments/v3/68d6f416-6062-4b73-913c-2100d6885226


