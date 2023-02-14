# Databricks notebook source
# MAGIC %md 
# MAGIC # Thread & Loop through scenarios

# COMMAND ----------

keyword_labels = ['Random State','No. Simulations','Cost Share Fixed','Price Threshold Fixed','Second Sim. Market Bias',
                  'Second Sim. Market Bias stddev','Third Sim. Parsyl Undercut','Simulation Name']
import numpy as np
from multiprocessing.pool import ThreadPool

n_simulations = 20 
random_states = np.random.randint(1,999999, size=n_simulations)
sub_simulations = np.random.choice([1000,2000,3000,4000,5000,7500,10000], size=n_simulations, replace=True)
cost_shares = np.random.beta(a=10,b=4,size=n_simulations)
price_thresholds = np.random.uniform(low=0.03, high=0.05, size=n_simulations)
biases = np.random.beta(a=2,b=2,size=n_simulations)
bias_std = np.random.beta(a=1, b=3, size=n_simulations)
undercut_amt = np.random.choice([0.05,0.06,0.07,0.08,0.09,0.1],size=n_simulations,replace=True)
names = [f"simulation_{i}" for i in range(n_simulations)]

def run_notebook(kwargs) : 
    """
    kwargs is a dict of kwargs
    """
    kwargs = {k : str(v) for k,v in kwargs.items()}
    dbutils.notebook.run(path='./fundraising-simulation-analysis',timeout_seconds=3600,arguments=kwargs)
all_args = zip(random_states,sub_simulations,cost_shares,price_thresholds,biases,bias_std,undercut_amt,names)

#all_scenarios = [dict(zip(keyword_labels, x)) for x in all_args]
#pool = ThreadPool(4)
#pool.map(run_notebook, all_scenarios)

# COMMAND ----------

# MAGIC %md 
# MAGIC # Vary market bias

# COMMAND ----------

n_simulations = 20 
random_states = [778511]*n_simulations
sub_simulations = [5000]*n_simulations
cost_shares = [0.75]*n_simulations
price_thresholds = np.random.uniform(low=0.03, high=0.05, size=n_simulations)
biases = np.linspace(0.01, 1.2, n_simulations)
bias_std = [0.2]*n_simulations#np.random.beta(a=1, b=3, size=n_simulations)
undercut_amt = [0.05]*n_simulations#np.random.choice([0.05,0.06,0.07,0.08,0.09,0.1],size=n_simulations,replace=True)
names = [f"simulation_bias_{i}" for i in range(n_simulations)]

all_args = zip(random_states,sub_simulations,cost_shares,price_thresholds,biases,bias_std,undercut_amt,names)

#all_scenarios = [dict(zip(keyword_labels, x)) for x in all_args]
#pool = ThreadPool(4)
#pool.map(run_notebook, all_scenarios)

# COMMAND ----------

# MAGIC %md 
# MAGIC # Vary undercut amount

# COMMAND ----------

n_simulations = 20 
random_states = [778511]*n_simulations
sub_simulations = [5000]*n_simulations
cost_shares = [0.75]*n_simulations
price_thresholds = np.random.uniform(low=0.03, high=0.05, size=n_simulations)
biases = [0.67]*n_simulations
bias_std = [0.2]*n_simulations#np.random.beta(a=1, b=3, size=n_simulations)
undercut_amt = np.linspace(0.01, 0.5,n_simulations)
names = [f"simulation_undercut_{i}" for i in range(n_simulations)]

all_args = zip(random_states,sub_simulations,cost_shares,price_thresholds,biases,bias_std,undercut_amt,names)

#all_scenarios = [dict(zip(keyword_labels, x)) for x in all_args]
#pool = ThreadPool(4)
#pool.map(run_notebook, all_scenarios)

# COMMAND ----------

# MAGIC %md
# MAGIC # Larger simulation

# COMMAND ----------

n_simulations = 200
random_states = np.random.randint(1,999999, size=n_simulations)
sub_simulations = [2000]*n_simulations
cost_shares = [0.75]*n_simulations
price_thresholds = np.random.uniform(low=0.03, high=0.15, size=n_simulations)
biases = np.random.uniform(low=0.01, high=1.2, size=n_simulations)
bias_std = np.random.beta(a=1, b=3, size=n_simulations)
undercut_amt = np.random.uniform(0.01, 0.5,n_simulations)
names = [f"simulation_largest_{i}" for i in range(n_simulations)]

all_args = zip(random_states,sub_simulations,cost_shares,price_thresholds,biases,bias_std,undercut_amt,names)

all_scenarios = [dict(zip(keyword_labels, x)) for x in all_args]
pool = ThreadPool(4)
pool.map(run_notebook, all_scenarios)

# COMMAND ----------

# MAGIC %md
# MAGIC # Vary seed

# COMMAND ----------

n_simulations = 100
random_states = np.random.randint(1,999999, size=n_simulations)
sub_simulations = [2000]*n_simulations
cost_shares = [0.75]*n_simulations
price_thresholds = [0.05]*n_simulations
biases = [0.5] *n_simulations 
bias_std = [0.15]*n_simulations
undercut_amt = [0.1]*n_simulations
names = [f"simulation_seed_only_{i}" for i in range(n_simulations)]

all_args = zip(random_states,sub_simulations,cost_shares,price_thresholds,biases,bias_std,undercut_amt,names)

all_scenarios = [dict(zip(keyword_labels, x)) for x in all_args]
pool = ThreadPool(4)
pool.map(run_notebook, all_scenarios)
