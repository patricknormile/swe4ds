# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

from datetime import datetime
allship_dir = 'dbfs:/FileStore/shared_uploads/pnormile@parsyl.com/arm_data/input_data/INFO_ARM_VESSEL_.csv'.replace('dbfs:','/dbfs')
clms_in = pd.read_csv(os.path.join(tables_dir,'all_claims_info.csv'), encoding = 'utf-8-sig')
clms_in['ETA POD'] = pd.to_datetime(clms_in['ETA POD:'])
clms_in['POD'] = clms_in['POD:'].str.lower()
clms_in_2021 = clms_in[clms_in['ETA POD'].between(datetime(2021,1,1),datetime(2021,12,31))]

# COMMAND ----------

arm_shipments = pd.read_csv(allship_dir)

# COMMAND ----------

arm_shipments[['Region_POD','Destino_final']].drop_duplicates()['Region_POD'].value_counts()

# COMMAND ----------

# MAGIC %md # Get instances of destinations

# COMMAND ----------

# MAGIC %md ## Shipment destinations

# COMMAND ----------

shipments_dest_reg = arm_shipments[['Destino_final','Region_POD']].drop_duplicates().copy().apply(lambda x : x.str.replace('(','').str.replace(')','').str.lower())
shipments_dest_reg.columns = ['destination','region']
shipments_dest_reg['search_value'] = shipments_dest_reg.apply(lambda x : x['destination'] + ', ' + x['region'],
                                                             axis = 1)
shipments_dest_reg = shipments_dest_reg.apply(lambda x : x.str.lower(), axis=1)
shipments_dest_reg['source'] = 'shipments'

# COMMAND ----------

shipments_dest_reg.sample(20)

# COMMAND ----------

clm_dests = clms_in['POD'].str.lower().drop_duplicates()

# COMMAND ----------

# MAGIC %md ## Claim destinations
# MAGIC 
# MAGIC Use the shipment destinations to add region for similarly named destinations

# COMMAND ----------

ship_reg_lookup = shipments_dest_reg[['destination','region']].set_index('destination').to_dict()['region']
ship_locs = np.array([*ship_reg_lookup.keys()])
def mindist(x) : 
    lev_vec = np.vectorize(lev_dist)
    distance = lev_vec(x, ship_locs)
    index = np.argmin(distance)
    most_sim = ship_locs[index]
    return most_sim

find_most_sim = np.vectorize(mindist)
similar_name = find_most_sim(clm_dests)
clm_dest_region = np.concatenate([clm_dests.values.reshape((-1,1)), similar_name.reshape((-1,1))], 
                            axis=1)
clm_dest_region = pd.DataFrame(clm_dest_region, columns=['destination','similar_name']).apply(lambda x : x.str.replace('(','').str.replace(')',''))
clm_dest_region['region'] = clm_dest_region['similar_name'].apply(lambda x : ship_reg_lookup[x])
clm_dest_region['region'] = np.where(clm_dest_region[['destination','similar_name']].apply(lambda x : lev_dist(x['destination'],x['similar_name']),
                                    axis=1) <= clm_dest_region[['destination','similar_name']].apply(lambda x : x.str.len(), axis=1).min(axis=1)-3,
                                     clm_dest_region['region'],
                                     ''
                                    )
clm_dest_region = clm_dest_region[['destination','region']]
clm_dest_region['search_value'] = clm_dest_region.apply(lambda x : x['destination'] + ', ' + x['region'],
                                                        axis = 1)
clm_dest_region['source'] = 'claims'
clm_dest_region.sample(10)

# COMMAND ----------

# MAGIC %md
# MAGIC # Find coordinates
# MAGIC 
# MAGIC ~350 destinations to check. should take at least 5 minutes

# COMMAND ----------

import requests, time
dest_region = pd.concat([shipments_dest_reg, clm_dest_region], axis=0).reset_index()

def get_coords_city(city_name) : 
    """
    use nominatim to search a name in maps & parse first value coordinates
    """
    query_uri = f"https://nominatim.openstreetmap.org/search?q={city_name.replace(' ','+')}&format=geocodejson"
    api_req = requests.get(query_uri).json()
    coords = api_req['features'][0]['geometry']['coordinates']
    time.sleep(0.95)
    return coords
def get_coords_row(row) :
    """
    search value sometimes too specific or not understandable
    try that first, if it doesn't work try just the destination
    otherwise, fail to (0,0)
    """
    try : 
        coords = get_coords_city(row['search_value'])
        search_term = 'value'
    except IndexError :
        try : 
            coords = get_coords_city(row['destination'])
            search_term = 'destination'
        except IndexError : 
            coords = [0.,0.]
            search_term = 'failed'
    return coords, search_term

coords_df = pd.DataFrame()
for i, row in dest_region.iterrows() : 
    coords, st = get_coords_row(row)
    coords_df_add = pd.DataFrame({'long':{i:coords[0]},'lat':{i:coords[1]},'step':{i:st}})
    coords_df = pd.concat([coords_df,coords_df_add])
    if i % 10 == 0 : 
        print(i)
    
coords_df

# COMMAND ----------

coords_df['step'].value_counts()

# COMMAND ----------

geo_locate_df = dest_region.merge(coords_df, left_index=True,right_index=True).drop('index', axis=1)
geo_locate_df = geo_locate_df[['destination','region','search_value','source','lat','long','step']]

# COMMAND ----------

geo_locate_df.to_pickle(os.path.join(public_dir('arm/assets'), "coordinate_lookup.pkl"))

# COMMAND ----------

#geo_locate_df[geo_locate_df['region']=='africa'].to_csv(base_dbfs_save_path + "/coordinate_lookup_africa.csv",index=False)

# COMMAND ----------

#get_file_url_arm('coordinate_lookup_africa.csv')
