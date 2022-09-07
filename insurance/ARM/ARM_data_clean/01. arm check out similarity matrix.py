# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

time_similarity_path = '/shipment_claim_similarity_matrix_comp_1.pkl'
geography_similarity_path = '/shipment_claim_similarity_matrix_comp_2.pkl'
word_similarity_path = '/shipment_claim_similarity_matrix_comp_3.pkl'

time_similarity = pd.read_pickle(base_dbfs_save_path + time_similarity_path)
geography_similarity = pd.read_pickle(base_dbfs_save_path + geography_similarity_path)
word_similarity = pd.read_pickle(base_dbfs_save_path + word_similarity_path)
in_all = [time_similarity,geography_similarity,word_similarity]

arm_shipments = pd.read_pickle(base_dbfs_save_path + '/arm_shipments_mod.pkl')
clms_in = pd.read_pickle(base_dbfs_save_path + '/arm_clms_mod.pkl')

# COMMAND ----------

maxmin_diff = lambda x : x.max().max() - x.min().min()
[*map(maxmin_diff, in_all)]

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

w = np.ones(3)/3.
equal_weight = combine_scores(in_all , w)
w = np.array([0.5 , 0.25, 0.25])
skew_time = combine_scores(in_all, w)

# COMMAND ----------

def find_all_clms_min(weight_matrix, shipment) : 
    '''
    for a given shipment, find all the claims where the mindist points to that shipment
    '''
    min_is_shipment = (weight_matrix.apply(lambda x : np.argmin(x), axis=0) == shipment)
    clm_cols = [y for x,y in zip(min_is_shipment, min_is_shipment.index) if x]
    return clm_cols
#equal_weight.apply(lambda x : np.argmin(x), axis=0).value_counts()
def get_clm_ids_from_cols(clm_list) : 
    n_list = [int(x[4:]) for x in clm_list]
    return n_list

clm_136, clm_136_sk = find_all_clms_min(equal_weight, 136), find_all_clms_min(skew_time, 136)
clm_id_136, clm_id_136_sk = get_clm_ids_from_cols(clm_136), get_clm_ids_from_cols(clm_136_sk)
[*map(len,[clm_id_136, clm_id_136_sk])]

# COMMAND ----------

def find_all_shipments_min(weight_matrix, claim) :
    '''
    for a given claim, find all the shipments where the mindist points to that claim
    '''
    min_is_claim = (weight_matrix.apply(lambda x : np.argmin(x), axis=1) == claim)
    return min_is_claim

arm_shipments.loc[find_all_shipments_min(equal_weight, 1254)]

# COMMAND ----------

arm_shipments['POL'].value_counts()

# COMMAND ----------

Valparaiso                5592
San Antonio               5545
Puerto Moin               4369
Paita                     3629
Callao                    3312
Puerto Caldera             546
Coronel                    441
Puerto Limon               121
Limon                      113
San Vicente                 69
Caldera                     63
Paranagua                   47
Puerto Moin (CMA)           15
Seattle                     12
Pisco                        4
Itapoa                       4
Lirquen                      4
Manatee                      3
San Jose                     3
Long Beach                   3
Port of London Gateway       2
Manzanillo, MX               2
Guayaquil                    1
Tarragona                    1
Balboa                       1
Gloucester (Holt)            1
Setubal                      1

# COMMAND ----------

clms_in.loc[1254]

# COMMAND ----------

skew_time.apply(lambda x : np.argmin(x), axis=1).value_counts().shape

# COMMAND ----------

arm_shipments.loc[136]

# COMMAND ----------

clms_in.loc[clm_id_136_sk]

# COMMAND ----------


