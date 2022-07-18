# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

in_files = files_under(base_dbfs_in_path[5:])
in_files

# COMMAND ----------

clms_in = pd.read_excel(in_files[-2].replace('dbfs:','/dbfs')).loc[:,:'$'].rename(mapper={'$':'STATUS'},axis=1)
clms_in.columns = [x.rstrip() for x in clms_in.columns]
clms_in

# COMMAND ----------

clms_in.isna().sum()

# COMMAND ----------

arm_shipments = pd.read_csv(in_files[-1].replace('dbfs:','/dbfs'), encoding='UTF-8')
#arm_shipments[~arm_shipments['Unnamed: 27'].isna()]

# COMMAND ----------

# MAGIC %md 
# MAGIC # Shipments per week
# MAGIC 
# MAGIC I believe these are 2021, Sem means week (semana), Emb has something to do with containers so you need to sum over that field (envase -> container)

# COMMAND ----------

arm_shipments.groupby('WEEK').agg({'POL':'count','Emb':np.sum}).plot()
plt.show()

# COMMAND ----------

# MAGIC %md # Fuzzy match
# MAGIC 
# MAGIC Fuzzy match claims to shipment based on time, product destination/origin

# COMMAND ----------

weektodate = lambda x : '2021-'+str(x)+'-0'
arm_shipments['date_week'] = pd.to_datetime(arm_shipments['WEEK'].apply(weektodate),format='%Y-%U-%w',)

# COMMAND ----------

arm_shipments['POL_ETD'] = pd.to_datetime(arm_shipments.POL_ETD,format='%m/%d/%y')
arm_shipments['POL_ETA'] = pd.to_datetime(arm_shipments.POD_ETA, format='%m/%d/%y %H:%M') #replace 0000-00-00 00:00:00
arm_shipments['POL_ETA']

# COMMAND ----------



# COMMAND ----------

# MAGIC %md ## Fruit type
# MAGIC 
# MAGIC This is very messy due to translation issues and the variety of goods. Not easy to compare accross languages

# COMMAND ----------

#arm_shipments['Productos'].value_counts().index

# COMMAND ----------

#clms_in['FRUIT'].value_counts()

# COMMAND ----------

from googletrans import Translator
translate = Translator(service_urls=['translate.google.com'])
translate.translate(text = 'UVAS',dest='en',src='spanish').text

# COMMAND ----------

items_esp = ['UVAS', 'PIÑA', 'MANZANAS', 'ARANDANOS', 'CEREZAS', 'CITRICOS',
       'NUECES', 'PALTAS', 'PERAS', 'KIWIS', 'CAROZOS', 'CIRUELAS', 'KION',
       'MANGOS', 'YUCA', 'PASAS', 'PIÑA CONGELADA', 'BANANOS', 'TUBERCULOS',
       'CONGELADOS', 'MATERIALES DE EMBALAJE Y OTROS', 'GRANADOS',
       'CIRUELAS DESHIDRATADAS', 'MELON', 'MANGO CONGELADO',
       'ALMENDRAS SIN CASCARA ', 'ROSA MOSQUETA', 'MALANGA', 'SANDIA',
       'PALTA CONGELADA', 'CARGA GENERAL', 'CASTANAS', 'JUGO NFC',
       'JUGO DE PIÑA CONGELADO Y CONCENTRADO', 'PLANTINES DE VID',
       'PULPA DE NARANJA CONGELADA', 'FERTLIZANTES']
"""
items_eng_translated = ['GRAPES','PINEAPPLE','APPLES','BLUEBERRIES','CHERRIES','CITRUS','WALNUTS'
,'AVOCADOS','PEARS','KIWIS','STONES','PLUMS','KION','MANGOS','YUCCA','RAISINS','FROZEN PINEAPPLE'
,'BANANAS','TUBERCULES','FROZEN','PACKAGING MATERIALS AND OTHERS','POMEGRANATE','DRIED PLUMS'
,'CANTALOUPE','FROZEN MANGO','SHELLED ALMONDS','ROSEHIP','MALANGA','WATERMELON','FROZEN AVOCADO'
,'GENERAL CARGO','CHESTNUTS','NFC JUICE','FROZEN PINEAPPLE JUICE AND CONCENTRATE','VINE SEEDLINGS'
,'FROZEN ORANGE PULP','FERTILIZERS']
assert len(items_esp) == len(items_eng_translated)"""

items_esp = [*arm_shipments['Productos'].value_counts().index]
translated = [translate.translate(text = x,dest='en',src='spanish').text.upper() for x in items_esp]
translate_map = dict(zip(items_esp,translated))
translate_map['ARANDANOS'] = 'BLUEBERRIES'
translate_map['CITRICOS'] = 'CITRUS'
translated = np.array([*translate_map.values()])
for k,v in translate_map.items() : 
    print(k, v)

# COMMAND ----------

[x for x in translate_map.values() if x not in clms_in['FRUIT'].value_counts().index]

# COMMAND ----------

# MAGIC %md ### Find similar names for translated shipments

# COMMAND ----------

clms_ref = np.array(list(set(clms_in['FRUIT'].value_counts().index.values).union({'YUCCA','BLUEBERRIES'})))
def mindist(x) : 
    lev_vec = np.vectorize(lev_dist)
    distance = lev_vec(x, clms_ref)
    index = np.argmin(distance)
    most_sim = clms_ref[index]
    return most_sim


items_eng_translated_array = np.array(translated)
find_most_sim = np.vectorize(mindist)
similar_lookup = dict(zip(items_eng_translated_array, find_most_sim(items_eng_translated_array)))
similar_lookup

# COMMAND ----------

# MAGIC %md #### Use this mapping to translate shipments to english
# MAGIC paltas are avocados in chilean spanish

# COMMAND ----------

span_eng_translate = {k : similar_lookup[v] if lev_dist(v, similar_lookup[v]) < 3 else v for k, v in translate_map.items()}
span_eng_translate

# COMMAND ----------

# add manual translations
span_eng_translate['PALTAS'] = 'AVOCADOS'
span_eng_translate['KIWIS'] = 'KIWIFRUIT'
span_eng_translate['YUCA'] = 'CASSAVA (SPANISH COMMON NAME YUCA)'
span_eng_translate['CAROZOS'] = 'STONE FRUIT' # should really change all peaches, nectarines, plums together to 'stone fruit'
span_eng_translate['PLUMS']='STONE FRUIT',
span_eng_translate['PLUM, SEE PEACHES AND NECTARINES']='STONE FRUIT'
span_eng_translate['NECTARINES']='STONE FRUIT'
span_eng_translate['PEACH, PLUM AND NECTARINE PRODUCTION']='STONE FRUIT'
span_eng_translate['PEACHES']='STONE FRUIT'
span_eng_translate['CANTALOUPES AND MUSKMELONS'] = 'MELON'

# COMMAND ----------

arm_shipments['Product_English'] = arm_shipments['Productos'].replace(span_eng_translate)
clms_in['FRUIT'] = clms_in['FRUIT'].replace({'PLUMS':'STONE FRUIT',
                                              'PLUM, SEE PEACHES AND NECTARINES':'STONE FRUIT',
                                              'NECTARINES':'STONE FRUIT',
                                              'PEACH, PLUM AND NECTARINE PRODUCTION':'STONE FRUIT',
                                              'PEACHES':'STONE FRUIT',
                                              'CANTALOUPES AND MUSKMELONS':'MELON'
                                             })
arm_shipments.sample(15)

# COMMAND ----------

shipment_by_fruit = arm_shipments['Product_English'].value_counts()

# COMMAND ----------

from datetime import datetime
clms_in['ETA POD'] = pd.to_datetime(clms_in['ETA POD'])
clm_by_fruit = clms_in[clms_in['ETA POD'].between(datetime(2021,1,1),datetime(2021,12,31))]['FRUIT'].replace(span_eng_translate).value_counts()

# COMMAND ----------

# MAGIC %md Translation is still really bad
# MAGIC 
# MAGIC Carozos - stone fruit? 

# COMMAND ----------

pd.concat([clm_by_fruit, shipment_by_fruit],axis=1, join='outer')

# COMMAND ----------

# MAGIC %md ## Origin/Destination

# COMMAND ----------

coordinate_lookup = pd.read_pickle(base_dbfs_save_path + "/coordinate_lookup.pkl")

# COMMAND ----------

#arm_shipments['POL'].value_counts(dropna=False)

# COMMAND ----------

#arm_shipments['POD'].value_counts(dropna=False)

# COMMAND ----------

#arm_shipments['Destino_final'].value_counts(dropna=False)

# COMMAND ----------

#clms_in['POL'].value_counts()

# COMMAND ----------

#clms_in['POD'].value_counts()

# COMMAND ----------

import googlemaps
gmap = googlemaps.Client('AIzaSyDzCQAVtu5orujpAl8kfHJS2rPJZwwpRWw')
#geocode_result = gmap.geocode('SAN ANTONIO, CHILE')
#geocode_result
#### api key doesn't work, need to pay for requests :( 🤪 

# COMMAND ----------

len(arm_shipments[['Destino_final','Region_POD']].drop_duplicates().set_index('Destino_final').to_dict()['Region_POD'])

# COMMAND ----------

import requests, time
def get_coords_city(city_name) : 
    query_uri = f"https://nominatim.openstreetmap.org/search?q={city_name.replace(' ','+')}&format=geocodejson"
    api_req = requests.get(query_uri).json()
    coords = api_req['features'][0]['geometry']['coordinates']
    return coords
    
print(get_coords_city('san antonio chile'))
time.sleep(1)
print(get_coords_city('hong kong'))

# COMMAND ----------

coordinate_lookup

# COMMAND ----------

(
    coordinate_lookup[coordinate_lookup['source']=='shipments']['destination'].nunique(), 
    len(coordinate_lookup[coordinate_lookup['source']=='shipments']['destination'])
)

# COMMAND ----------

shipment_coord_lookup = (coordinate_lookup[coordinate_lookup['source']=='shipments']\
                         .sort_values(['destination','step'], ascending=[True,False])\
                         .set_index('destination')\
                         .groupby(pd.Grouper(level='destination'))\
                         .agg(
                             lat = pd.NamedAgg('lat', lambda x: x[0]),
                             long = pd.NamedAgg('long', lambda x: x[0]),
                             #step = pd.NamedAgg('step', lambda x: x[0])
                         )
                        )
#shipment_coord_lookup = shipment_coord_lookup[~((shipment_coord_lookup['lat']==0) & (shipment_coord_lookup['long']==0))]
clm_coord_lookup = (coordinate_lookup[coordinate_lookup['source']=='claims']\
                         .sort_values(['destination','step'], ascending=[True,False])\
                         .set_index('destination')\
                         .groupby(pd.Grouper(level='destination'))\
                         .agg(
                             lat = pd.NamedAgg('lat', lambda x: x[0]),
                             long = pd.NamedAgg('long', lambda x: x[0]),
                             #step = pd.NamedAgg('step', lambda x: x[0])
                         )
                        )

# COMMAND ----------

arm_shipments['Destino_final'] = arm_shipments['Destino_final'].str.lower().str.replace('(','').str.replace(')','')
clms_in['POD'] = clms_in['POD'].str.lower().str.replace('(','').str.replace(')','')

# COMMAND ----------

arm_shipments_loc = arm_shipments.merge(shipment_coord_lookup,
                                        left_on = 'Destino_final',
                                        right_index=True,
                                        how='left'
                                       )
clms_loc = clms_in.merge(clm_coord_lookup,
                         left_on = 'POD',
                         right_index=True,
                         how='left')

# COMMAND ----------

# MAGIC %md # Claims matching time period
# MAGIC now we have somewhat cleaned up names, rough idea on location, and time, try to see how many candidate shipments there are for a claim

# COMMAND ----------

arm_shipments_loc.head()

# COMMAND ----------

clms_loc.head()

# COMMAND ----------

# MAGIC %md ## Spanning Date period for shipments

# COMMAND ----------

import datetime as dt
arm_shipments_loc['ETA - ETD (DIAS)'] = arm_shipments_loc['ETA - ETD (DIAS)'].replace({'#VALUE!':0}).astype(int)
arm_shipments_loc['time_upper_bound'] = arm_shipments_loc['date_week'] + (arm_shipments_loc['ETA - ETD (DIAS)']+7).map(dt.timedelta)
arm_shipments_loc.sample(4)

# COMMAND ----------

import geopandas as gpd
arm_shipments_loc['geometry'] = gpd.points_from_xy(arm_shipments_loc['long'], arm_shipments_loc['lat'], crs="EPSG:4326").to_crs(epsg=3310)
clms_loc['geometry'] = gpd.points_from_xy(clms_loc['long'], clms_loc['lat'], crs="EPSG:4326").to_crs(epsg=3310)

# COMMAND ----------

arm_shipments_loc.to_pickle(base_dbfs_save_path + '/arm_shipments_mod.pkl')
clms_loc.to_pickle(base_dbfs_save_path + '/arm_clms_mod.pkl')

# COMMAND ----------

# MAGIC %md ## See how many possible shipments correspond to claim
# MAGIC 
# MAGIC First check if in time range (usually a few hundred/thousand possible shipments per claim)
# MAGIC 
# MAGIC Then narrow down by good type (if matches)
# MAGIC 
# MAGIC Then narrow by location
# MAGIC 
# MAGIC Otherwise, we'll see how many non-matches their are

# COMMAND ----------

clms_loc_21 = clms_loc[clms_loc['ETA POD'].between(datetime(2021,1,3),datetime(2021,12,31))].copy()
def track_reduction(clms, shipments,distance, lev_dist) : 
    clm_poss = {}
    for i, row in clms.iterrows() : 
        insert = {}
        t, good, point = row['ETA POD'], row['FRUIT'], row['geometry']
        insert['time'] = t
        insert['fruit'] = good
        insert['point'] = point
        f1 = (shipments['time_upper_bound'] >= t)
        f2 = (shipments['date_week'] <= t)
        poss_shipments_idx = shipments[f1 & f2].index
        tdf = shipments.loc[poss_shipments_idx]
        all_possible_dict = {'size':tdf.shape[0], 'df':tdf}
        insert['all_possible'] = all_possible_dict
        flt_df = tdf[tdf['Product_English']==good]
        goods_filt_dict = {'size':flt_df.shape[0], 'df':flt_df}
        insert['filtered_goods'] = goods_filt_dict
        # another step for lev distance < x ? 
        dist = gpd.GeoSeries(flt_df['geometry']).distance(point) # do this at top? 
        flt_df['distance'] = dist
        close_df = flt_df[flt_df['distance'] < distance]
        prox_dict = {'size':close_df.shape[0],'df':close_df}
        insert['filtered_proximity'] = prox_dict
        clm_poss[i] = insert
    return clm_poss
clm_poss = track_reduction(clms_loc_21, arm_shipments_loc, 2000, 2)

# COMMAND ----------

def track_reduction(clms, shipments,distance, lev_dist_param) : 
    """
    variable names are 👎
    """
    # super slow
    clm_poss = {}
    for i, row in clms.iterrows() : 
        insert = {}
        t, good, point = row['ETA POD'], row['FRUIT'], row['geometry']
        insert['time'] = t
        insert['fruit'] = good
        insert['point'] = point
        f1 = (shipments['time_upper_bound'] >= t)
        f2 = (shipments['date_week'] <= t)
        poss_shipments_idx = shipments[f1 & f2].index
        tdf = shipments.loc[poss_shipments_idx]
        dist = gpd.GeoSeries(tdf['geometry']).distance(point) # do this at top? 
        tdf['distance'] = dist
        all_possible_dict = {'size':tdf.shape[0], 'df':tdf}
        insert['all_possible'] = all_possible_dict
        flt_df = tdf[tdf['Product_English'].apply(lambda x : lev_dist(x,good)) < lev_dist_param]
        goods_filt_dict = {'size':flt_df.shape[0], 'df':flt_df}
        insert['filtered_goods'] = goods_filt_dict
        close_df = flt_df[flt_df['distance'] < distance]
        prox_dict = {'size':close_df.shape[0],'df':close_df}
        insert['filtered_proximity'] = prox_dict
        # reverse order - distance then goods
        flt_space_df = tdf[tdf['distance'] < distance]
        filt_first_dict = {'size':flt_space_df.shape[0],'df':flt_space_df}
        insert['proximity_first'] = filt_first_dict
        # then limit by goods
        text_diff_df = flt_space_df[flt_space_df['Product_English'].apply(lambda x : lev_dist(x,good)) < lev_dist_param]
        final_add_dict = {'size':text_diff_df.shape[0],'df':text_diff_df}
        insert['word_after_prox'] = final_add_dict
        clm_poss[i] = insert
    return clm_poss
clm_poss = track_reduction(clms_loc_21, arm_shipments_loc, 8000, 8)

# COMMAND ----------

def get_sequence(possible) : 
    """
    say hello to even more terrible variable names
    """
    idx, fruit, time_bound, goods_type, distance, dist_first, goods_second = [],[],[],[],[],[],[]
    for k,v in possible.items() : 
        idx.append(k)
        fruit.append(v['fruit'])
        time_bound.append(v['all_possible']['size'])
        goods_type.append(v['filtered_goods']['size'])
        distance.append(v['filtered_proximity']['size'])
        dist_first.append(v['proximity_first']['size'])
        goods_second.append(v['word_after_prox']['size'])
    names = ['clm_id','fruit','time_bound_size','size_after_goods_filter','size_after_distance_filter',
            'size_after_proximity_first','size_after_goods_second']
    lists = [idx, fruit, time_bound, goods_type, distance, dist_first, goods_second]
    df = pd.DataFrame(dict(zip(names,lists)))
    df['timebound_zeros'] = np.where(df['time_bound_size']==0,1,0)
    df['goods_filter_zeros'] = np.where(df['size_after_goods_filter']==0,1,0)
    df['distance_filter_zeros'] = np.where(df['size_after_distance_filter']==0,1,0)
    df['proximity_first_zeros'] = np.where(df['size_after_proximity_first']==0,1,0)
    df['goods_second_zeros'] = np.where(df['size_after_goods_second']==0,1,0)
    return df

test_df = get_sequence(clm_poss)

# COMMAND ----------

test_df.mean()

# COMMAND ----------

test_df.groupby('fruit').mean()

# COMMAND ----------

# MAGIC %md # Similarity based approach

# COMMAND ----------

clm_poss[3626]['word_after_prox']['df']

# COMMAND ----------

#from scipy.spatial import distance_matrix
def score_time(ship_tbl, clm_tbl, ship_field = 'time_upper_bound', clm_field='ETA POD') : 
    """
    distance between all claims & shipments by time
    """
    ship_vals = (ship_tbl[ship_field].astype('int64')//1e9).values.reshape((-1,1))
    clm_vals = (clm_tbl[clm_field].astype('int64')//1e9).values.reshape((-1,1))
    #dmat = distance_matrix(ship_vals.reshape(-1,1), clm_vals.reshape(-1,1), 1)
    dmat = ship_vals - clm_vals.T
    return dmat

def score_distance(ship_tbl, clm_tbl, ship_field = 'geometry', clm_field='geometry') :
    """
    distance between claims & shipments by destination distance
    """
    ship_vals = gpd.GeoSeries(ship_tbl[ship_field])
    clm_vals = gpd.GeoSeries(clm_tbl[clm_field])
    D = np.zeros((ship_vals.shape[0], clm_vals.shape[0]))
    # find a faster way to do this with numpy, can easily be vectorized
    n0,n1 = len(ship_vals), len(clm_vals)
    d_list = [v0.distance(v1) for v0, v1 in product(ship_vals, clm_vals)]
    D = np.array(d_list).reshape((n0,n1))
    """
    for i,x_ in enumerate(ship_vals) : 
        for j,y_ in enumerate(clm_vals) : 
            D[i,j] = x_.distance(y_)"""
    return D

def score_word(ship_tbl, clm_tbl, ship_field = 'Product_English', clm_field='FRUIT') :
    """
    lev_dist between items
    """
    ship_vals = ship_tbl[ship_field].values.reshape((-1,1))
    clm_vals = clm_tbl[clm_field].values.reshape((-1,1)).T
    D = np.vectorize(lev_dist)(ship_vals, clm_vals)
    """D = np.zeros((ship_vals.shape[0], clm_vals.shape[0]))
    for i, x_ in enumerate(ship_vals) : 
        for j, y_ in enumerate(clm_vals) : 
            D[i,j] = lev_dist(x_, y_)"""
    return D

def normalize_scores(scores) : 
    """
    keep zeros at zero, but scale down by min/max
    """
    return (scores / (scores.max() - scores.min()))
def standardize_scores(scores) : 
    """
    keep zeros at zero, but scale down by std
    """
    return scores / scores.std()

x, y = arm_shipments_loc.sample(50), clms_loc_21.sample(30)
normalize_scores(score_word(x,y))

# COMMAND ----------

def combine_scores(*arrays_w_weights) : 
    """
    weight the difference matrices and combine to one
    """
    
    weights = arrays_w_weights[-1]
    arrays = arrays_w_weights[:-1][0]
    assert len(weights) == len(arrays), 'different # weights & arrays'
    assert np.sum(weights) == 1, 'weights need to add to 1'
    shape = arrays[0].shape
    for i,a in enumerate(arrays[1:],1) :
        assert arrays[i-1].shape == a.shape
    aw = [a * w for a, w in zip(arrays, weights)] # array times weight
    fnc = lambda v0,v1 : v0 + v1 # add up each one
    return reduce(fnc, aw)

def get_all(x,y) : 
    return score_time(x,y), score_distance(x,y), score_word(x,y)

x,y = arm_shipments_loc.sample(500), clms_loc_21.sample(20)

arrs = list(map(normalize_scores,get_all(x,y)))
w = np.array((1,1,1))/3
combine_scores(arrs, w).shape

# COMMAND ----------

# MAGIC %md ## Big similarity matrix

# COMMAND ----------

arrs = list(map(normalize_scores,get_all(arm_shipments_loc,clms_loc_21)))
w = np.array((0.5,0.3,0.2))
big_matrix = combine_scores(arrs,w)

# COMMAND ----------

big_matrix.shape

# COMMAND ----------

clms_21_cols = [f"clm_{i}" for i in clms_loc_21.index]
df_sim = pd.DataFrame(big_matrix, index=arm_shipments_loc.index, columns=clms_21_cols)
df_sim.to_pickle(base_dbfs_save_path + "/shipment_claim_similarity_matrix.pkl")

# COMMAND ----------

for i,arr in enumerate(arrs,1) : 
    df_ = pd.DataFrame(arr, index=arm_shipments_loc.index, columns=clms_21_cols)
    sp = f"/shipment_claim_similarity_matrix_comp_{i}.pkl"
    df_.to_pickle(base_dbfs_save_path + sp)
    print('saved',sp)
    

# COMMAND ----------

# MAGIC %md ### To do
# MAGIC  - play with parameters of similarity matrix
# MAGIC  - try some other similarity matrix for goods (like cosine similarity, vectorized words/translated words) 

# COMMAND ----------

# MAGIC %md 
# MAGIC # Value of cargo
# MAGIC 
# MAGIC You can estimate the value of each shipment with the info in the pdf

# COMMAND ----------

import tabula
page2 = tabula.read_pdf(in_files[2].replace('dbfs:','/dbfs'), 
                        pages=2, 
                        area = (150,0, 500, 500)
                       )
page2[0]

# COMMAND ----------

page2 = tabula.read_pdf(in_files[2].replace('dbfs:','/dbfs'), 
                        pages=2, 
                        area = (50,450, 320, 1000)
                       )
page2[0]
