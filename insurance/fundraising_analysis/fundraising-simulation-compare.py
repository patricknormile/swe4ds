# Databricks notebook source
# MAGIC %run "./fundraising-simulation-utils"

# COMMAND ----------

root_path = public_dir('fundraise')
paths = [*Path(root_path).iterdir()]
def get_object(name) : 
    """
    open up folder containing pickle file
    read pickle file
    return object
    """
    file_path = os.path.join(root_path, name, 'simulation_results_object.pkl')
    with open(file_path, 'rb') as file : 
        obj = pickle.load(file)
    return obj


# COMMAND ----------

bias_names = [x.name for x in paths if '_bias_' in x.name]
undercut_names = [x.name for x in paths if '_undercut_' in x.name] 

bias_objs = [*map(get_object,bias_names)]
undercut_objs = [*map(get_object,undercut_names)]

# COMMAND ----------

# MAGIC %md
# MAGIC # Smaller sims

# COMMAND ----------

def market_share(data=None, winner=None) : 
    """
    take in simulation data & calculate market share
    """
    market = data['winning_premium'].sum()
    winner_market = data[data['winner']==winner]['winning_premium'].sum()
    return winner_market / market
def loss_ratio(data) : 
    """
    calculate loss ratio for dataset
    """
    claims = data['claims_cost'].sum()
    prem = data['winning_premium'].sum()
    return claims / prem
parsyl_market_share = partial(market_share, winner='parsyl')
markets_market_share = partial(market_share, winner='market')
def parsyl_loss_ratio(data) : 
    return loss_ratio(data[data['winner']=='parsyl'])
def market_loss_ratio(data) : 
    return loss_ratio(data[data['winner']=='market'])

def sim_premium(data=None, winner=None) : 
    """
    take in simulation data & calculate market share
    """
    winner_market = data[data['winner']==winner]['winning_premium'].sum()
    return winner_market
parsyl_premium = partial(sim_premium, winner='parsyl')
market_premium = partial(sim_premium, winner='market')

def make_table(list_of_objs, sim='third') : 
    listtable=[
        (
            x.simulation_inputs['market_bias_mean'],
            x.simulation_inputs['parsyl_undercut'],
            parsyl_market_share(x.simulations[sim]['simulation_data']),
            parsyl_loss_ratio(x.simulations[sim]['simulation_data']),
            parsyl_premium(x.simulations[sim]['simulation_data']),
            markets_market_share(x.simulations[sim]['simulation_data']),
            market_loss_ratio(x.simulations[sim]['simulation_data']),
            market_premium(x.simulations[sim]['simulation_data'])
        ) 
        for x in list_of_objs
    ]
    df=pd.DataFrame(listtable, columns=['bias','undercut','parsyl_market_share','parsyl_loss_ratio','parsyl_premium',
                                        'markets_market_share','market_loss_ratio','market_premium'])
    return df

df_bias = make_table(bias_objs)
plt.scatter(df_bias['bias'],df_bias['parsyl_market_share'],marker='o')

# COMMAND ----------

# MAGIC %md 
# MAGIC ## Vary bias

# COMMAND ----------

plt.scatter(df_bias['bias'],df_bias['parsyl_loss_ratio'],marker='o')

# COMMAND ----------

plt.scatter(df_bias['parsyl_market_share'],df_bias['parsyl_loss_ratio'],marker='o')
plt.scatter(df_bias['parsyl_market_share'],df_bias['market_loss_ratio'],marker='.')

# COMMAND ----------

# MAGIC %md 
# MAGIC ## Vary undercut

# COMMAND ----------

df_undercut = make_table(undercut_objs)
plt.scatter(df_undercut['undercut'],df_undercut['parsyl_market_share'],marker='o')

# COMMAND ----------

plt.scatter(df_undercut['undercut'],df_undercut['parsyl_loss_ratio'],marker='o')

# COMMAND ----------

plt.scatter(df_undercut['parsyl_market_share'],df_undercut['parsyl_loss_ratio'],marker='o')
plt.scatter(df_undercut['parsyl_market_share'],df_undercut['market_loss_ratio'],marker='.')

# COMMAND ----------

# MAGIC %md
# MAGIC # Larger

# COMMAND ----------

larger_sim_names = [x.name for x in paths if 'simulation_larger_' in x.name]
larger_sim_objs = [*map(get_object,larger_sim_names)]

# COMMAND ----------

df = make_table(larger_sim_objs, 'third')

# COMMAND ----------

df

# COMMAND ----------

plt.scatter(df['parsyl_market_share'],df['parsyl_loss_ratio'])
plt.scatter(df['markets_market_share'], df['market_loss_ratio'])

# COMMAND ----------

plt.scatter(df['parsyl_premium'],df['parsyl_loss_ratio'])
plt.scatter(df['market_premium'], df['market_loss_ratio'])
plt.legend(['parsyl','market'])

# COMMAND ----------

import re
first_names = [x.name for x in paths if re.match("simulation_\d",x.name) is not None]
first_objs = [*map(get_object,first_names)]
df_first = make_table(first_objs,'third')
plt.scatter(df_first['parsyl_market_share'],df_first['parsyl_loss_ratio'])
plt.scatter(df_first['parsyl_market_share'], df_first['market_loss_ratio'])
plt.legend(['parsyl','market'])

# COMMAND ----------

plt.scatter(df['parsyl_premium'],df['parsyl_loss_ratio'])
plt.scatter(df['parsyl_premium'], df['market_loss_ratio'])
plt.legend(['parsyl','market'])

# COMMAND ----------

# MAGIC %md
# MAGIC # Largest

# COMMAND ----------

larger_sim_objs_cache = [x for x in larger_sim_objs]

# COMMAND ----------

paths = [*Path(root_path).iterdir()]
larger_sim_names = [x.name for x in paths if 'simulation_largest_' in x.name]
larger_sim_objs = [*map(get_object,larger_sim_names)]
df_large = make_table(larger_sim_objs, 'first')
plt.scatter(df_large['parsyl_market_share'],df_large['parsyl_loss_ratio'])
plt.scatter(df_large['parsyl_market_share'], df_large['market_loss_ratio'])
plt.legend(['parsyl','market'])
plt.show()
plt.scatter(df_large['parsyl_premium'],df_large['parsyl_loss_ratio'])
plt.scatter(df_large['parsyl_premium'], df_large['market_loss_ratio'])
plt.legend(['parsyl','market'])
plt.show()

# COMMAND ----------

pfit = np.polyfit(df_large['parsyl_market_share'],df_large['parsyl_loss_ratio'],2)
mfit = np.polyfit(df_large['parsyl_market_share'], df_large['market_loss_ratio'],2)
pfnc = np.poly1d(pfit)
mfnc = np.poly1d(mfit)
x = np.linspace(0.4, 0.72,50)
plt.plot(x, pfnc(x))
plt.plot(x, mfnc(x))
plt.legend(['parsyl','market'])


# COMMAND ----------

# MAGIC %md
# MAGIC ## the plot

# COMMAND ----------

parsyl_blue = '#29ACF0'
dark_navy = '#063554'
charcoal_blue = '#42718D'
goldenrod = '#FCD873'
colors = [parsyl_blue,dark_navy,charcoal_blue,goldenrod]
matplotlib.rcParams['axes.prop_cycle'] = matplotlib.cycler(color=colors) 
x = np.linspace(0.4, 0.72,50)
parsyl_x, parsyl_curve = x, pfnc(x)
market_x, market_curve = x, mfnc(x)

# COMMAND ----------

plt.figure(figsize=(20,16))
plt.plot(parsyl_x, parsyl_curve, color=parsyl_blue)
plt.plot(market_x, market_curve, color=dark_navy)
plt.legend(['Parsyl','Competition'])
plt.ylabel('Loss Ratio')
plt.xlabel('Parsyl Market Share',)
plt.xticks([])
plt.yticks([])
plt.show()

# COMMAND ----------

df_large = make_table(larger_sim_objs, 'second')
plt.scatter(df_large['parsyl_market_share'],df_large['parsyl_loss_ratio'])
plt.scatter(df_large['parsyl_market_share'], df_large['market_loss_ratio'])
plt.legend(['parsyl','market'])
plt.show()
plt.scatter(df_large['parsyl_premium'],df_large['parsyl_loss_ratio'])
plt.scatter(df_large['parsyl_premium'], df_large['market_loss_ratio'])
plt.legend(['parsyl','market'])
plt.show()

# COMMAND ----------

df_large = make_table(larger_sim_objs, 'third')
df_large = df_large[(~df_large.isna()).all(axis=1)]
plt.scatter(df_large['parsyl_market_share'],df_large['parsyl_loss_ratio'])
plt.scatter(df_large['parsyl_market_share'], df_large['market_loss_ratio'])
plt.legend(['parsyl','market'])
plt.show()
plt.scatter(df_large['parsyl_premium'],df_large['parsyl_loss_ratio'])
plt.scatter(df_large['parsyl_premium'], df_large['market_loss_ratio'])
plt.legend(['parsyl','market'])
plt.show()

# COMMAND ----------

import seaborn as sns
data=df_large.melt(value_vars=['parsyl_loss_ratio','market_loss_ratio'],id_vars=['parsyl_premium'])
sns.scatterplot(data=df_large.melt(value_vars=['parsyl_loss_ratio','market_loss_ratio'],id_vars=['parsyl_premium']), x='parsyl_premium',y='value',hue='variable')

# COMMAND ----------

sns.regplot(data=df_large,x='parsyl_premium',y='parsyl_loss_ratio')
sns.regplot(data=df_large,x='parsyl_premium',y='market_loss_ratio')
plt.legend(['parsyl','market'])

# COMMAND ----------

# MAGIC %md 
# MAGIC # Seed only

# COMMAND ----------

paths = [*Path(root_path).iterdir()]
seed_names = [x.name for x in paths if 'simulation_seed_only_' in x.name]
seed_objs = [*map(get_object,seed_names)]
df_seed = make_table(seed_objs, 'first')
plt.scatter(df_seed['parsyl_market_share'],df_seed['parsyl_loss_ratio'])
plt.scatter(df_seed['parsyl_market_share'], df_seed['market_loss_ratio'])
plt.legend(['parsyl','market'])
plt.show()
plt.scatter(df_seed['parsyl_premium'],df_seed['parsyl_loss_ratio'])
plt.scatter(df_seed['parsyl_premium'], df_seed['market_loss_ratio'])
plt.legend(['parsyl','market'])
plt.show()

# COMMAND ----------

df_seed = make_table(seed_objs, 'second')
plt.scatter(df_seed['parsyl_market_share'],df_seed['parsyl_loss_ratio'])
plt.scatter(df_seed['parsyl_market_share'], df_seed['market_loss_ratio'])
plt.legend(['parsyl','market'])
plt.show()
plt.scatter(df_seed['parsyl_premium'],df_seed['parsyl_loss_ratio'])
plt.scatter(df_seed['parsyl_premium'], df_seed['market_loss_ratio'])
plt.legend(['parsyl','market'])
plt.show()

# COMMAND ----------

df_seed = make_table(seed_objs, 'third')
plt.scatter(df_seed['parsyl_market_share'],df_seed['parsyl_loss_ratio'])
plt.scatter(df_seed['parsyl_market_share'], df_seed['market_loss_ratio'])
plt.legend(['parsyl','market'])
plt.show()
plt.scatter(df_seed['parsyl_premium'],df_seed['parsyl_loss_ratio'])
plt.scatter(df_seed['parsyl_premium'], df_seed['market_loss_ratio'])
plt.legend(['parsyl','market'])
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC # New plan

# COMMAND ----------

df_large_1 = make_table(larger_sim_objs, 'first')
df_large_2 = make_table(larger_sim_objs, 'second')
df_large_3 = make_table(larger_sim_objs, 'third')

# COMMAND ----------

d=seed_objs[0].simulations['third']['simulation_data'] # first and second are always 60%, last can be less than 60%. what if more than 60%?
d['parsyl_estloss'] / d['parsyl_premium'] # change 70%

# COMMAND ----------

seed_objs[0].simulation_inputs

# COMMAND ----------

d

# COMMAND ----------

x=parsyl_premium_1(100000,'apple')
x[0]/x[1]
#def :fjfjfjffunction on data 1 and 2 that changes parsyl offered premium and takes simulation parameters in as inputs use the object you created as input
def new_parsyl_prem(data, new_lr) : 
    """
    redo the simulation with the new loss ratio and track results
    """
    return data['parsyl_estloss'] / new_lr
    
def new_winning_premium_1(data, new_lr, simulation_inputs) : 
    """
    redo the simulation with the new loss ratio and track results
    """
    price_threshold = simulation_inputs['price_threshold_fixed']
    market_prem = data['market_premium']
    parsyl_premium_update = new_parsyl_prem(data, new_lr) 
    logical_condition = (parsyl_premium_update <= (1 - price_threshold) * market_prem)
    new_winner = np.where(logical_condition, 'parsyl','market')
    new_winning_premium = np.where(logical_condition, parsyl_premium_update, market_prem)
    out_data = data.copy()
    out_data['parsyl_premium'] = parsyl_premium_update
    out_data['winner'] = new_winner
    out_data['winning_premium'] = new_winning_premium
    return out_data

def new_winning_premium_2(data, new_lr, simulation_inputs) : 
    return new_winning_premium_1(data, new_lr, simulation_inputs)

def new_winning_premium_3(data, new_lr, simulation_inputs) : 
    """
    parsyl will undercut market since it knows the price
    """
    price_threshold = simulation_inputs['price_threshold_fixed']
    parsyl_undercut = simulation_inputs['parsyl_undercut'] 
    parsyl_premium_update = new_parsyl_prem(data, new_lr) 
    market_prem = data['market_premium']
    logical_condition = (parsyl_premium_update <= (1 - parsyl_undercut) * market_prem)
    undercut_prem = np.where(logical_condition, (1 - parsyl_undercut) * market_prem, parsyl_premium_update)
    logical_condition = (undercut_prem <= (1 - price_threshold) * market_prem)
    new_winner = np.where(logical_condition, 'parsyl', 'market')
    new_winning_premium = np.where(logical_condition, undercut_prem, market_prem)
    out_data = data.copy()
    out_data['parsyl_premium'] = undercut_prem
    out_data['winner'] = new_winner
    out_data['winning_premium'] = new_winning_premium
    return out_data    
    
def resimulate(simex, new_lr) : 
    """
    resimulate all data with new loss ratio target
    """
    if 'resimulation' not in simex.simulations.keys() : 
        simex.simulations['resimulation'] = {'first':{},'second':{},'third':{}}
    inputs = simex.simulation_inputs
    data_1 = simex.simulations['first']['simulation_data'].copy()
    data_2 = simex.simulations['second']['simulation_data'].copy()
    data_3 = simex.simulations['third']['simulation_data'].copy()

    new_data_1 = new_winning_premium_1(data_1, new_lr, inputs)
    new_data_2 = new_winning_premium_2(data_2, new_lr, inputs)
    new_data_3 = new_winning_premium_3(data_3, new_lr, inputs)
    
    simex.simulations['resimulation']['first'][new_lr] = new_data_1
    simex.simulations['resimulation']['second'][new_lr] = new_data_2
    simex.simulations['resimulation']['third'][new_lr] = new_data_3

ex=seed_objs[0]
resimulate(ex, 0.7)
ex.simulations['resimulation']['third']

# COMMAND ----------

#lr_range = np.linspace(0.4, 0.8, 20)
#for x in larger_sim_objs : 
#    for lr in lr_range : 
#        resimulate(x, lr)

# COMMAND ----------

#for x in seed_objs : 
lr_range = np.linspace(0.4, 0.8, 20)
x = seed_objs[-40]
for lr in lr_range : 
    resimulate(x, lr)
x
def make_table_new(simex, sim='third') : 
    listtable=[
        (
            simex.simulation_inputs['market_bias_mean'],
            simex.simulation_inputs['parsyl_undercut'],
            k,
            parsyl_market_share(v),
            parsyl_loss_ratio(v),
            parsyl_premium(v),
            markets_market_share(v),
            market_loss_ratio(v),
            market_premium(v)
        ) 
        for k,v in simex.simulations['resimulation'][sim].items()
    ]
    df=pd.DataFrame(listtable, columns=['bias','undercut','lr','parsyl_market_share','parsyl_loss_ratio','parsyl_premium',
                                        'markets_market_share','market_loss_ratio','market_premium'])
    return df
dct1, dct2, dct3 = {}, {}, {}
for x in seed_objs : 
    for lr in lr_range : 
        resimulate(x, lr)
    dct1[x.simulation_inputs['input_random_state']] = make_table_new(x,'first')
    dct2[x.simulation_inputs['input_random_state']] = make_table_new(x,'second')
    dct3[x.simulation_inputs['input_random_state']] = make_table_new(x,'third')
dct3

# COMMAND ----------

dct2

# COMMAND ----------

def plot_all(d) : 
    df = pd.concat([v for k,v in d.items()], axis=0)
    plt.figure()
    #plt.scatter(df['parsyl_loss_ratio'], df['parsyl_market_share'])
    #plt.scatter(df['market_loss_ratio'],df['markets_market_share'])
    plt.scatter(df['parsyl_market_share'], df['parsyl_loss_ratio'])
    #plt.scatter(df['parsyl_market_share'],df['market_loss_ratio'])
    plt.hlines(0.5, 0.05, 0.95)
    plt.legend(['parsyl','market'])
    plt.xlabel('parsyl market share')
    plt.ylabel('loss ratio')
    plt.show()
plot_all(dct1)
plot_all(dct2)
plot_all(dct3)
