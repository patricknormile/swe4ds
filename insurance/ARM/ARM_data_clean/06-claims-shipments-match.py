# Databricks notebook source
# MAGIC %pip install geopy

# COMMAND ----------

# MAGIC %run "./arm_config"

# COMMAND ----------

# MAGIC %md # Import tables

# COMMAND ----------

asset_path = public_dir('arm/assets')
arm_shipments = pd.read_pickle(os.path.join(asset_path, 'arm_shipments_mod.pkl'))
clms_in = pd.read_pickle(os.path.join(asset_path, 'arm_clms_mod.pkl'))

# COMMAND ----------

arm_shipments.head()

# COMMAND ----------

clms_in.head()

# COMMAND ----------

# MAGIC %md # Check shipper comparison

# COMMAND ----------

import nltk
from nltk import word_tokenize
def text_process(x) : 
    return (
        x
        .lower()
        .replace('-',' ')
        .replace('.','')
        .replace(',','')
        .replace('\'','')
        .replace('/','')
        .replace('(','')
        .replace(')','')
    )
clms_in['shipper_clean'] = clms_in['Naviera/Aerolínea:'].apply(text_process)
clms_in['operator_clean'] = clms_in['OPERADOR'].apply(text_process)
clms_in['vessel_clean'] = clms_in['NAVE'].apply(text_process)
arm_shipments['shipper_clean'] = arm_shipments['Naviera'].apply(text_process)
arm_shipments['vessel_clean'] = arm_shipments['VESSEL '].apply(text_process)

# COMMAND ----------

arm_shipments.shipper_clean.value_counts(dropna=False,normalize=True).cumsum()

# COMMAND ----------

clms_in['operator_clean'].value_counts(dropna=False, normalize=True).cumsum()

# COMMAND ----------

clms_in.shipper_clean.value_counts(dropna=False, normalize=True).cumsum()

# COMMAND ----------

# MAGIC %md #Fuzzy Match
# MAGIC 
# MAGIC 
# MAGIC Pre-compute a bunch of distance calculations between the two data sets so when looping through claims you can retrieve pre-computed values rather than re-computing millions of times

# COMMAND ----------

# MAGIC %md #### Text similarity
# MAGIC 
# MAGIC 
# MAGIC Product, POD, POL, shipper, vessel

# COMMAND ----------

from datetime import datetime
from geopy.distance import distance
clms_near_2021 = clms_in[clms_in['ETA POD:'].between(datetime(2020,11,15), datetime(2022,2,15))]


def text_distance(a, b) : 
    """
    text distance of array 
    if equal, distance is zero
    if strict containment ('company a' vs 'new name of org dba company a') then zero
    otherwise, levenshtein distance
    """
    if a == b : 
        out = 0
    elif a in b or b in a : 
        out = 0
    else : 
        out = lev_dist(a, b)
    return out
# vectorize function
td_vec = np.vectorize(text_distance)

def create_distance(clm_fld, ship_fld) : 
    """
    take field from claims & shipment 
    create distance matrix organized by most freq values
    """
    clms_list, ship_list = [*clms_near_2021[clm_fld].value_counts().index], [*arm_shipments[ship_fld].value_counts().index]
    clms_x, ship_y = np.meshgrid(clms_list, ship_list, indexing='ij')
    # values close to zero are close (literal distance) far from zero is bad
    dist = td_vec(clms_x, ship_y)
    # reflect & scale to 0-1. Values of 1 are high score (close), values close to zero are far apart
    # returns 'score' rather than distance
    #dist = (( dist.max(axis=1).reshape((-1,1)) - dist) / dist.max(axis=1).reshape((-1,1)))
    return clms_list, ship_list, dist

def retrieve_lookup_value(val_c, val_s, list_c, list_s, dist_array) : 
    """
    find the pre-computed distance value between val_c & val_s
    given precomputed distance dist_array organized by list_c & list_s
    """
    i_c, i_s = list_c.index(val_c) , list_s.index(val_s) 
    return dist_array[i_c, i_s]

    
#### Shipper distance matrix

clms_ship, ship_ship, ship_dist = create_distance('operator_clean','shipper_clean')


def retrieve_shipper_dist(ship_c, ship_s) : 
    """
    lookup value from pre-computed shipper distance array
    ship_c -> ship on claims data set
    ship_s -> ship on shipment data set
    """
    return retrieve_lookup_value(ship_c, ship_s, clms_ship, ship_ship, ship_dist) 
#retrieve_shipper_dist('msc','cma cgm')


#### Vessel distance matrix
# takes >1 minute, ~500 unq values
clms_vessel, ship_vessel, vessel_dist = create_distance('vessel_clean','vessel_clean')

def retrieve_vessel_dist(vessel_c, vessel_s) : 
    """
    lookup value from pre-computed vessel distance array
    vessel_c -> vessel on claims data set
    vessel_s -> vessel on shipment data set
    """
    return retrieve_lookup_value(vessel_c, vessel_s, clms_vessel, ship_vessel, vessel_dist)


    
#### Product similarity

clms_prod, ship_prod, prod_dist = create_distance('product','product')
def retrieve_product_dist(product_c, product_s) : 
    """
    lookup value from pre-computed product distance array
    product_c -> product on claims data set
    product_s -> product on shipment data set
    """
    return retrieve_lookup_value(product_c, product_s, clms_prod, ship_prod, prod_dist)


#### POL similarity
# small because ~7 unique values

clms_pol, ship_pol, pol_dist = create_distance('POL_clean','POL_clean')
def retrieve_pol_dist(pol_c, pol_s) : 
    """
    lookup value from pre-computed POL distance array
    pol_c -> POL from claims data set
    pol_s -> POL from shipment data set
    """
    return retrieve_lookup_value(pol_c, pol_s, clms_pol, ship_pol, pol_dist)


#### Destination similarity (based on text)

clms_pod, ship_pod, pod_dist = create_distance('POD','Destino_final')
def retrieve_pod_dist(pod_c, pod_s) : 
    """
    lookup value from pre-computed POD distance array
    based on string similarity, not lat/long
    pod_c -> POD from claims data set
    pod_s -> POD from shipment data set (Destino_final)
    """
    return retrieve_lookup_value(pod_c, pod_s, clms_pod, ship_pod, pod_dist)

# COMMAND ----------

# MAGIC %md #### Continuous variable similarity
# MAGIC 
# MAGIC Date, lat/long distance

# COMMAND ----------

from datetime import timedelta
arm_shipments['POD_ETA'] = np.where(arm_shipments['POD_ETA'].isna(), arm_shipments['POL_ETD'] + timedelta(days=20), arm_shipments['POD_ETA'])
time_dist = lambda x, y : (x - y).days
time_dist_vec = np.vectorize(time_dist)
space_dist_vec = np.vectorize(distance)

#### Time distance (absolute) 

def create_distance_date(clm_fld, ship_fld) : 
    """
    pre-compute distance of date fields to be referenced later
    """
    clms_list, ship_list = [*np.unique(clms_near_2021[clm_fld].dt.to_pydatetime())] , \
                                [*np.unique(arm_shipments[ship_fld].dt.to_pydatetime())]
    clms_x, ship_y = np.meshgrid(clms_list, ship_list, indexing='ij')
    dist = time_dist_vec(clms_x, ship_y)
    dist = np.abs(dist)
    #dist = (( dist.max(axis=1).reshape((-1,1)) - dist) / dist.max(axis=1).reshape((-1,1)))
    return clms_list, ship_list, dist


clms_time, ship_time, time_dist = create_distance_date('ETA POD:','POD_ETA')
def retrieve_time_dist(time_c, time_s) : 
    """
    retrieve pre-computed time distance from matrix
    time_c -> datetime from claims data
    time_s -> datetime form shipment data
    """
    
    return retrieve_lookup_value(time_c, time_s, clms_time, ship_time, time_dist)
   
    

#### Space dist (based on reverse geocode lookup)

def create_distance_space(clm_fld_lat, clm_fld_long, ship_fld_lat, ship_fld_long) : 
    """
    pre-compute distance of space fields to be referenced later
    """
    clms_dstnct = clms_near_2021[[clm_fld_lat,clm_fld_long]].drop_duplicates()
    ship_dstnct = arm_shipments[[ship_fld_lat,ship_fld_long]].drop_duplicates()
    clms_lat, clms_long = [*clms_dstnct[clm_fld_lat].values], [*clms_dstnct[clm_fld_long].values]
    ship_lat, ship_long = [*ship_dstnct[ship_fld_lat].values], [*ship_dstnct[ship_fld_long].values]
    lookup = {(clat, clong, slat, slong) : distance((clat,clong), (slat, slong)).km
             for clat, clong in zip(clms_lat, clms_long)
                 for slat, slong in zip(ship_lat, ship_long)}
    
    
    return clms_lat, clms_long, ship_lat, ship_long, lookup
clms_lat, clms_long, ship_lat, ship_long, lookup = create_distance_space('lat','long','lat','long')    
def retrieve_podspace_dist(clm_lat, clm_long, ship_lat, ship_long) : 
    """
    retrieve pre-computed distance 
    """
    return lookup[(clm_lat, clm_long, ship_lat, ship_long)]


# COMMAND ----------

# MAGIC %md # Capture distances for each claim/shipment combo

# COMMAND ----------

retrieve_podspace_dist(34.0536909, -118.242766, 22.2937215, 114.17045937406948)

# COMMAND ----------

clm_cols = ['operator_clean','vessel_clean','product','POL_clean','POD','ETA POD:',('lat','long')]
ship_cols = ['shipper_clean','vessel_clean','product','POL_clean','Destino_final','POD_ETA',('lat','long')]
fncs = [retrieve_shipper_dist, retrieve_vessel_dist, retrieve_product_dist, retrieve_pol_dist, retrieve_pod_dist, retrieve_time_dist, retrieve_podspace_dist]
assert len(clm_cols)==len(ship_cols)==len(fncs)

# COMMAND ----------

retrieve_time_dist(clms_near_2021['ETA POD:'].iloc[929], arm_shipments['POD_ETA'].iloc[20])

# COMMAND ----------

from sklearn.preprocessing import MinMaxScaler

def create_array_1d(clms_col, ship_col, lf) : 
    """
    create comparison array where rows are claims & cols are shipments
    """
    n_c,n_s = len(clms_col), len(ship_col)
    out = np.zeros((n_c, n_s))
    for i, c in enumerate(clms_col.values) : 
        for j, s in enumerate(ship_col.values) : 
            out[i,j] = lf(c,s)
    return out
def create_array_1dtime(clms_col, ship_col, lf) : 
    """
    modified for time
    """
    n_c,n_s = len(clms_col), len(ship_col)
    clms_col = clms_col.dt.to_pydatetime()
    ship_col = ship_col.dt.to_pydatetime()
    out = np.zeros((n_c, n_s))
    for i, c in enumerate(clms_col) : 
        for j, s in enumerate(ship_col) : 
            out[i,j] = lf(c,s)
    return out
def create_array_2d(clms_col0, clms_col1, ship_col0, ship_col1, lf) : 
    """
    create comparison with 2d lookup
    """
    assert (len(clms_col0) == len(clms_col1)) and (len(ship_col0) == len(ship_col1)) 
    n_c,n_s = len(clms_col0), len(ship_col0)
    out = np.zeros((n_c, n_s))
    for i, (c0, c1) in enumerate(zip(clms_col0.values, clms_col1.values)) :
        for j, (s0, s1) in enumerate(zip(ship_col0.values, ship_col1.values)) : 
            out[i,j] = lf(c0, c1, s0, s1)
    return out


class FuzzyMerge() : 
    
    def __init__(self) : 
        self.clms_id = clms_near_2021.index
        self.ship_id = arm_shipments.index
        self.cols = [f"ship_{x}" for x in self.ship_id]
        clms, ship = clms_near_2021.copy(), arm_shipments.copy()
        self.combined_table = None
        self.shipper_array = create_array_1d(clms[clm_cols[0]], ship[ship_cols[0]], fncs[0])
        print("shipper array created (1 of 7)")
        self.vessel_array = create_array_1d(clms[clm_cols[1]], ship[ship_cols[1]], fncs[1])
        print("vessel array created (2 of 7)")
        self.product_array = create_array_1d(clms[clm_cols[2]], ship[ship_cols[2]], fncs[2])
        print("product array created (3 of 7)")
        self.pol_array = create_array_1d(clms[clm_cols[3]], ship[ship_cols[3]], fncs[3])
        print("POL array created (4 of 7)")
        self.pod_array = create_array_1d(clms[clm_cols[4]], ship[ship_cols[4]], fncs[4])
        print("POD array created (text based) (5 of 7)")
        self.eta_time_array = create_array_1dtime(clms[clm_cols[5]], ship[ship_cols[5]], fncs[5])
        print("ETA time array created (6 of 7)")
        self.pod_estdist_array = create_array_2d(clms[clm_cols[6][0]], clms[clm_cols[6][1]], 
                                                 ship[ship_cols[6][0]], ship[ship_cols[6][1]],
                                                 fncs[6]
                                                )
        print("POD array created (est. distance based) (7 of 7)")
        
        self.table_obj = [self.shipper_array,self.vessel_array,self.product_array,self.pol_array,
                          self.pod_array,self.eta_time_array,self.pod_estdist_array]
        
    def save_as_tables(self, base_path) : 
        """
        save each indv. table so can be used later
        """
        tables = ['shipper','vessel','product','pol','pod','pod_eta','space']
        
        assert len(tables) == len(self.table_obj)
        
        for n, t in zip(tables, self.table_obj) : 
            tdf = pd.DataFrame(t, columns=self.cols, index=self.clms_id)
            tdf.to_parquet(os.path.join(base_path, f"{n}.parquet"))
            print(f"saved {n} table in {base_path}")
        return self
    
    def scale(self) : pass
            
    def combine_weights(self, weights) : 
        """
        combine with weights
        """
        
        assert len(weights) == len(self.table_obj)
        self.weights = weights
        result = np.zeros_like(self.table_obj[0])
        for w,t in zip(self.weights, self.table_obj) : 
            result += w * t
        self.combined_table = result
        
        
        
    def save_combined_table(self, base_path, name) : 
        """
        save combined table in base_path space
        """
        
        assert self.combined_table is not None
        assert name.endswith('.parquet')
        tdf = pd.DataFrame(self.combined_table, columns = self.cols, index=self.clms_id)
        tdf.to_parquet(os.path.join(base_path, name))
        

# COMMAND ----------

save_path = public_dir('arm/assets/fuzzy')
Path(save_path).mkdir(exist_ok=True)

fuzz = FuzzyMerge()
fuzz.save_as_tables(save_path)

# COMMAND ----------

weights = [2,2,4,4,1,2,1]
fuzz.combine_weights(weights).save_combined_table(save_path, 'combined_product_pol_importand.parquet')

# COMMAND ----------

# MAGIC %md # WARNING: Everything below this takes forever!!!!!!!!!
# MAGIC 
# MAGIC 
# MAGIC Although this should not be run in the future, I'm keeping it because it does save some artifacts so I can remember how they are created.

# COMMAND ----------


def extract_features_claim(clm) : 
    """
    extract comparable features from claim to compare to shipments
    """
    exp_deliv_date = clm['ETA POD:']
    shipper = clm['operator_clean']
    vessel = clm['vessel_clean']
    pol = clm['POL_clean']
    product = clm['product']
    pod = clm['POD']
    pod_estlat = clm['lat']
    pod_estlong = clm['long']
    pod_estloc = clm['geometry']
    return {
        'exp_deliv_date':exp_deliv_date,
        'product':product,
        'shipper':shipper,
        'vessel':vessel,
        'pol':pol,
        'pod':pod,
        'pod_estlat':pod_estlat,
        'pod_estlong':pod_estlong,
        'pod_estloc':pod_estloc
    }

class FuzzyClaimMatch() : 
    
    def __init__(self, clm) : 
        self.clm = clm
        self.clm_features = extract_features_claim(clm)
        self.etd = self.clm_features['exp_deliv_date']
        self.product = self.clm_features['product']
        self.shipper = self.clm_features['shipper']
        self.vessel = self.clm_features['vessel']
        self.pol = self.clm_features['pol']
        self.pod = self.clm_features['pod']
        self.pod_estlat = self.clm_features['pod_estlat']
        self.pod_estlong = self.clm_features['pod_estlong']
        self.pod_estloc = self.clm_features['pod_estloc']
        # default values to none
        self.near_date_shipments = None
        self.date_shipment_idx = None
        self.dates_shipment_idx = None
        self.product_shipment_idx = None
        self.shipper_shipment_idx = None
        self.vessel_shipment_idx = None
        self.pol_shipment_idx = None
        self.pod_shipment_idx = None
        self.pod_est_shipment_idx = None
        

    def _find_within_date(self, days, arm_shipments=arm_shipments) : 
        """
        find all claims within range
        """
        lbound, ubound = self.etd - pd.Timedelta(days=days), self.etd + pd.Timedelta(days=days)
        possible = arm_shipments[(arm_shipments['POD_ETA'] <= ubound) & (arm_shipments['POD_ETA'] >= lbound)].copy()
        possible['day_diff'] = (possible['POD_ETA'] - self.etd).dt.days
        possible['day_diff_magnitude'] = possible['day_diff'].apply(abs)
        shipments = possible[['POD_ETA','day_diff','day_diff_magnitude']].sort_values('day_diff_magnitude',
                                                                                      ascending=True)
        return shipments
    
    def find_within_date(self, days, arm_shipments=arm_shipments) : 
        """
        find all shipments within day range
        """
        lbound, ubound = self.etd - pd.Timedelta(days=days), self.etd + pd.Timedelta(days=days)
        possible = arm_shipments[(arm_shipments['POD_ETA'] <= ubound) & (arm_shipments['POD_ETA'] >= lbound)].copy()
        possible['day_diff'] = (possible['POD_ETA'] - self.etd).dt.days
        possible['day_diff_magnitude'] = possible['day_diff'].apply(abs)
        shipments = possible[['POD_ETA','day_diff','day_diff_magnitude']].sort_values('day_diff_magnitude',
                                                                                      ascending=True)
        self.date_shipment_idx = [*shipments.index]
        return self
        
    
    def find_within_dates(self, day_range:range, arm_shipments=arm_shipments) : 
        """
        loop through a few day values
        """
        self.near_date_shipments = {i:self._find_within_date(i, arm_shipments) for i in day_range}
        
        return self
    
    def dates_shipment_index(self) : 
        """
        turn to dict
        """
        assert self.near_date_shipments is not None, 'create within dates dictionary'
        self.dates_shipment_idx = {k:[*v.index] for k,v in self.near_date_shipments.items()}
        return self.dates_shipment_idx
    
    def find_same_product(self, arm_shipments=arm_shipments) : 
        """
        find shipments with cleaned product name exactly equal to claim product name
        future - similar fruit?
        """
        shipments = arm_shipments[arm_shipments['product']==self.product].copy()
        shipments = shipments[['product']]
        self.product_shipment_idx = [*shipments.index]
        return self
    
    def find_same_shipper(self, arm_shipments=arm_shipments) : 
        """
        find shipments with exact same cleaned shipper
        """
        shipments = arm_shipments[arm_shipments['shipper_clean']==self.shipper].copy()
        self.shipper_shipment_idx = [*shipments.index]
        return self
    
    def find_same_vessel(self, arm_shipments=arm_shipments) : 
        """
        find shipments with exact same cleaned vessel name
        """
        shipments = arm_shipments[arm_shipments['vessel_clean'] == self.vessel].copy()
        self.vessel_shipment_idx = [*shipments.index]
        return self
    
    def find_same_pol(self, arm_shipments=arm_shipments) : 
        """
        find shipments with exact same cleaned POL
        """
        shipments = arm_shipments[arm_shipments['POL_clean']==self.pol].copy()
        self.pol_shipment_idx = [*shipments.index]
        return self
    
    def find_same_pod(self, arm_shipments=arm_shipments) : 
        """
        find shipments with exact same (not cleaned) POD
        """
        shipments = arm_shipments[arm_shipments['POD']==self.pod].copy()
        self.pod_shipment_idx = [*shipments.index]
        return self
    
    def find_similar_pod_estloc(self, km, arm_shipments=arm_shipments) :
        """
        find shipments within a range of km to claim by reverse geocode lookup
        could be problematic if claim geocode lookup is wrong & the match
        shipment is wrong
        """
        coords = (self.pod_estlat, self.pod_estlong)
        distance_km = lambda x : distance(coords, (x['lat'], x['long'])).km
        shipments = arm_shipments.copy()
        shipments['distance'] = shipments.apply(distance_km, axis=1)
        shipments = shipments[shipments['distance'] <= km].sort_values('distance',
                                                                      ascending=True)
        
        self.pod_est_shipment_idx = [*shipments.index]
        return self
        
    def run_all_comparisons(self, daybound, kmbound, arm_shipments=arm_shipments) : 
        """
        chain all the above functions to find out how many times a shipment appears
        """
        (
            self
            .find_within_date(daybound, arm_shipments)
            .find_same_product(arm_shipments)
            .find_same_shipper(arm_shipments)
            .find_same_vessel(arm_shipments)
            .find_same_pol(arm_shipments)
            .find_same_pod(arm_shipments)
            .find_similar_pod_estloc(kmbound, arm_shipments)
        )

    def count_all(self) : 
        """
        count up how often each shipment idx appears to get an idea for score
        """

        assert self.date_shipment_idx is not None
        assert self.product_shipment_idx is not None
        assert self.shipper_shipment_idx is not None
        assert self.vessel_shipment_idx is not None
        assert self.pol_shipment_idx is not None
        assert self.pod_shipment_idx is not None
        assert self.pod_est_shipment_idx is not None
        all_idx_array = np.array(
            list(
                set(self.date_shipment_idx)
                .union(set(self.product_shipment_idx))
                .union(set(self.shipper_shipment_idx))
                .union(set(self.vessel_shipment_idx))
                .union(set(self.pol_shipment_idx))
                .union(set(self.pod_shipment_idx))
                .union(set(self.pod_est_shipment_idx))
            )
        )
        all_arrays = [self.date_shipment_idx,
                      self.product_shipment_idx,
                      self.shipper_shipment_idx,
                      self.vessel_shipment_idx,
                      self.pol_shipment_idx,
                      self.pod_shipment_idx, 
                      self.pod_est_shipment_idx
                     ]
        array_names = ['date','product','shipper','vessel','pol','pod_name','pod_loc']
        def dict_output(x) : 
            """
            make list of how many arrays shipment appears in & which ones
            """
            counter = np.sum([1 if x in l else 0 for l in all_arrays])
            tracker = [y for l,y in zip(all_arrays, array_names) if x in l]
            return counter,tracker
        self.fuzzy_counter = {x:dict_output(x) for x in all_idx_array}
        return self.fuzzy_counter

            
        
def compare_by_date(clm,arm_shipments=arm_shipments) : 
    """
    get all claims within a range of dates to clm eta
    """
    clm_feat = extract_features_claim

# COMMAND ----------

#ship_dist.min(axis=1), ship_dist.max(axis=1)

# COMMAND ----------

#(( ship_dist.max(axis=1).reshape((-1,1)) - ship_dist) / ship_dist.max(axis=1).reshape((-1,1))).shape

# COMMAND ----------

#ship_dist.max(axis=1).reshape((1,-1))

# COMMAND ----------

#ex = FuzzyClaimMatch(clms_near_2021.loc[267])
#ex.find_within_dates(range(2,6)).dates_shipment_index()
#ex.find_similar_pod_estloc(500)
#ex.run_all_comparisons(4, 500)
#ex.count_all()

# COMMAND ----------

# MAGIC %md ### Sparkify this
# MAGIC 
# MAGIC iterrows is far too slow, need to speed up & saving/loading as a pickle file is too slow
# MAGIC 
# MAGIC see if you can make a df column that is structtype & speed this up

# COMMAND ----------

def get_counter(row, arm_shipments=arm_shipments, daybound=10, kmbound=400) : 
    """
    """
    fz = FuzzyClaimMatch(row)
    fz.run_all_comparisons(daybound, kmbound, arm_shipments)
    return fz.count_all()

def fuzzy_match_all_claims(clms=clms_near_2021, 
                           arm_shipments=arm_shipments,
                           daybound=10,
                           kmbound=400
                          ) : 
    """
    run fuzzy matching on all claims and collect in a dictionary
    each one takes a while due to distance calc so expect this to take some time
    """
    outdict = {}
    for i, row in clms.iterrows() : 
        counter = get_counter(row, arm_shipments, daybound, kmbound)
        outdict[i] = counter
    return outdict

# COMMAND ----------

# MAGIC %md ### Run accross claims
# MAGIC 
# MAGIC If this doesn't work, may need to do notebook calls with free parameters

# COMMAND ----------

# Command took 19.70 hours on single-node-large 🫠
#fuzzy0 = fuzzy_match_all_claims(clms_near_2021, 
#                               arm_shipments, 
#                               10, 
#                               400
#                              )

#with open(os.path.join(asset_path, 'fuzzy_10day_400km.pkl'), 'wb') as file : 
#        pickle.dump(fuzzy0,file,protocol=pickle.HIGHEST_PROTOCOL)

# COMMAND ----------

#Command took 22.95 hours -- by pnormile@parsyl.com at 6/25/2022, 2:05:08 PM on single-node-large
#fuzzy1 = fuzzy_match_all_claims(clms_near_2021, 
#                               arm_shipments, 
#                               20, 
#                               800
#                              )
#with open(os.path.join(asset_path, 'fuzzy_20day_800km.pkl'), 'wb') as file : 
#        pickle.dump(fuzzy1,file,protocol=pickle.HIGHEST_PROTOCOL)

# COMMAND ----------

#fuzzy2 = fuzzy_match_all_claims(clms_near_2021, 
#                               arm_shipments, 
#                               5, 
#                               200
#                              )
#with open(os.path.join(asset_path, 'fuzzy_5day_200km.pkl'), 'wb') as file : 
#        pickle.dump(fuzzy2,file,protocol=pickle.HIGHEST_PROTOCOL)

# COMMAND ----------

#df = pd.DataFrame().from_dict(fuzzy0[1035]).T
#df.columns = ['count','source']
#df[df['count']==4].reset_index()

# COMMAND ----------

#fuzzy0.keys()

# COMMAND ----------

#fuzzy0[1035]

# COMMAND ----------

def save_as_df(fuzzydict, df_path) : 
    """
    save the df as a parquet file
    """
    
    df_out = pd.DataFrame()
    for k , v in fuzzydict.items() : 
        subdf = pd.DataFrame().from_dict(v).T
        subdf = subdf.reset_index()
        subdf.columns = ['shipment', 'countmatch','matches']
        subdf['claim'] = k
        df_out = pd.concat([df_out, subdf], axis=0)

    df_out.to_parquet(df_path)
    
#save_as_df(fuzzy0, os.path.join(asset_path, 'fuzzy_10day_400km.parquet'))

# COMMAND ----------

#save_as_df(fuzzy1, os.path.join(asset_path, 'fuzzy_20day_800km.parquet'))
