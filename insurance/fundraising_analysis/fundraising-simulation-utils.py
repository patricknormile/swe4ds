# Databricks notebook source
# Create widgets
dbutils.widgets.text('Random State','48465')
dbutils.widgets.text('No. Simulations', '5000')
dbutils.widgets.text('Cost Share Fixed', '0.75')
dbutils.widgets.text('Price Threshold Fixed','0.03')
dbutils.widgets.text('Second Sim. Market Bias', '0.35')
dbutils.widgets.text('Second Sim. Market Bias stddev','0.1')
dbutils.widgets.text('Third Sim. Parsyl Undercut','0.05')
dbutils.widgets.text('Simulation Name', 'unnamed')
# Load variables
input_random_state = int(dbutils.widgets.get('Random State'))
input_n = int(dbutils.widgets.get('No. Simulations'))
cost_share_fixed = float(dbutils.widgets.get('Cost Share Fixed'))
price_threshold_fixed = float(dbutils.widgets.get('Price Threshold Fixed'))
market_bias_mean = float(dbutils.widgets.get('Second Sim. Market Bias'))
market_bias_std = float(dbutils.widgets.get('Second Sim. Market Bias stddev'))
parsyl_undercut = float(dbutils.widgets.get('Third Sim. Parsyl Undercut'))
sim_name = dbutils.widgets.get('Simulation Name')

# COMMAND ----------

import pandas as pd
import numpy as np 
import os
import pickle
from pyspark.sql import SQLContext
from itertools import product
from functools import reduce, partial
from pyspark.sql.types import IntegerType, StringType, DoubleType, StructType, ArrayType, StructField, BooleanType
from pyspark.sql import DataFrame
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
sns.set()
class RepoException(BaseException) : pass
from pathlib import Path
import sys
import os
import re
shared = 'shared'
iterations = 0
while True : 
    shared = '../' + shared
    iterations += 1
    if os.path.exists(shared) : 
        sys.path.append(os.path.abspath(shared))
        break
    elif iterations > 100 : 
        RepoException("Shared directory not found")

from dbenv import db_name, project_dir, public_dir
#parsyl_blue = '#29ACF0'
#dark_navy = '#063554'
#charcoal_blue = '#42718D'
#goldenrod = '#FCD873'
#colors = [parsyl_blue,dark_navy,charcoal_blue,goldenrod]
#matplotlib.rcParams['axes.prop_cycle'] = matplotlib.cycler(color=colors) 
from pyspark.sql import functions as f
from pyspark.sql.window import Window
from pyspark.sql.functions import lit, col, udf
pd.set_option('max_rows', 200)
pd.set_option('display.max_columns', None)

# COMMAND ----------

product_level = sql("""
select 
   product
   ,percentile(predicted_loss_rate_blended, 0.5 ) as predicted_rate
from prod_silver.arm_chile_peru_lhf_predictions
where pod_region in ('Europa','Asia','USA Costa Este','Mediterraneo','Costa Oeste Sud America','USA Costa Oeste','Rusia','India','Medio Oriente','Costa Este Sud America','Canada Este','Mexico','Caribe','Canada Oeste')
and product in (select distinct product from prod_silver.arm_chile_peru_lhf_technical_rate)
group by 
    product
""")

overall = sql("""
select 
   percentile(predicted_loss_rate_blended, 0.5 ) as predicted_rate
from prod_silver.arm_chile_peru_lhf_predictions
where pod_region in ('Europa','Asia','USA Costa Este','Mediterraneo','Costa Oeste Sud America','USA Costa Oeste','Rusia','India','Medio Oriente','Costa Este Sud America','Canada Este','Mexico','Caribe','Canada Oeste')
and product in (select distinct product from prod_silver.arm_chile_peru_lhf_technical_rate)
""")
product_freq, overall_freq = product_level.toPandas(),overall.toPandas()
med_predicted = overall_freq['predicted_rate'].values[0] # need to weight by different amount
loss_size = sql('select distinct product, expected_loss_size, est_price_per_container from prod_silver.arm_chile_peru_lhf_technical_rate').toPandas()
_ = loss_size.set_index('product').to_dict()
exp_loss_size = _['expected_loss_size']
price_per_container = _['est_price_per_container']
crop_dist = sql("""
with total_values as (
  select 
  case when `Item` = 'Apples' then 'apple'
      when `Item` = 'Avocados' then 'avocado'
      when `Item` = 'Blueberries' then 'blueberry'
      when `Item` = 'Cherries' then 'cherry'
      when `Item` = 'Grapes' then 'grape'
      when `Item` = 'Kiwi fruit' then 'kiwifruit'
      when `Item` = 'Mangoes, guavas and mangosteens' then 'mango'
      when `Item` = 'Pears' then 'pear'
      when `Item` = 'Pineapples' then 'pineapple'
      when `Item` = 'Plums and sloes' then 'plum'
      when `Item` in ('Orange','Lemons and limes','Pomelos and grapefruits') then 'citrus'
  end as product    
  , sum(`Value`) as value
  from prod_bronze.faostat_crops_data_2018_2021
  where unit = 'tonnes' and 1 is not null
  group by 1
  order by 2 desc
)
, filtered as (
  select 
    product
    , value
  from total_values
  where product is not null
)
, filtered_sum as (
  select sum(value) as all_value, sum(1) as cnt
  from filtered
)
select a.product, a.value / b.all_value as pct_value, (a.value / b.all_value)*0.35 + (1.0/b.cnt) *0.65 as adj_pct_value -- used to make weights less extreme and closer to flat average
from filtered a, filtered_sum b""").toPandas().set_index('product')
assert product_freq.shape[0] == crop_dist.shape[0]
join_to_weight = product_freq.set_index('product').join(crop_dist)
assert join_to_weight.shape[0] == product_freq.shape[0]
middle_predicted = (join_to_weight['adj_pct_value'] * join_to_weight['predicted_rate']).sum()

# COMMAND ----------

product_lookup = product_freq.set_index('product').to_dict()['predicted_rate']

def premium(TIV, product, loss_rate, cost_share = cost_share_fixed) :
    """
    TIV - total insured value over course of year
    product - one of the possible products
    loss_rate - assumed loss rate, poisson lambda rate of containers
    cost share - fixed amount so that it doesn't assume parsyl covers all losses
    
    calculates est # of containers
    then makes that into amount of losses
    calculates premium
    """
    assert product in product_lookup.keys()
    container_price = price_per_container[product]
    avg_loss = price_per_container[product]
    n_containers = TIV / container_price
    losses = avg_loss * n_containers * loss_rate * cost_share
    premium = losses / 0.6
    return losses, premium

def parsyl_premium_1(TIV, product) : 
    loss_rate = product_lookup[product]
    return premium(TIV, product, loss_rate)

def market_premium_1(TIV, product) : 
    loss_rate = middle_predicted
    return premium(TIV, product, loss_rate)
    
def single_instance(TIV, product, prem_fncs = [parsyl_premium_1, market_premium_1], price_threshold = price_threshold_fixed, cost_share = cost_share_fixed) : 
    """
    TIV - total insured value over course of year
    product - one of the possible products
    prem_fncs - list of two functions for determining premium rate (first is parsyl, second is market)
    
    function will calculate premium offered by parsyl & determine a winner
    then it will simulate a loss history & determine actual loss history
    
    all outputs will be stored in a dict & returned
    """
    ### inputs
    out_dict = {}
    out_dict['TIV'] = TIV
    out_dict['product'] = product
    
    ### premium calculation
    parsyl_pfunc, market_pfunc = prem_fncs[0], prem_fncs[1]
    parsyl_est, market_est = parsyl_pfunc(TIV, product), market_pfunc(TIV, product)
    parsyl_estloss, parsyl_prem = parsyl_est
    market_estloss, market_prem = market_est
    winner = 'parsyl' if parsyl_prem <= market_prem * (1-price_threshold) else 'market'
    winning_prem = parsyl_prem if parsyl_prem <= market_prem * (1-price_threshold) else market_prem
    out_dict['winner'] = winner
    out_dict['parsyl_estloss'] = parsyl_estloss
    out_dict['parsyl_premium'] = parsyl_prem
    out_dict['market_estloss'] = market_estloss
    out_dict['market_premium'] = market_prem
    out_dict['winning_premium'] = winning_prem
    
    ### simulation
    poisson_lambda = product_lookup[product]
    out_dict['poisson_lambda'] = poisson_lambda
    container_price = price_per_container[product]
    out_dict['container_price'] = container_price
    avg_loss = exp_loss_size[product]
    out_dict['average_loss'] = avg_loss
    n_containers = round(TIV / container_price)
    out_dict['n_containers'] = n_containers
    n_claims_containers = np.random.poisson(lam=poisson_lambda, size=n_containers).sum()
    out_dict['n_claims_containers'] = n_claims_containers
    claims_cost = n_claims_containers * avg_loss * cost_share
    out_dict['claims_cost'] = claims_cost
    
    return out_dict

tiv_func = lambda x : np.random.gamma(2.5, 2000000,size=x)
product_func = lambda x : np.random.choice(crop_dist.index, size=x, replace=True, p= crop_dist['adj_pct_value'])


dict_to_dfrow = lambda d, i : pd.DataFrame(d, index=[i])
def simulate_many(TIVs = tiv_func(100), products = product_func(100), 
                 prem_fncs = [parsyl_premium_1, market_premium_1], price_threshold = price_threshold_fixed, cost_share = cost_share_fixed) : 
    """
    input simulated values & create data table based on win/lose rules
    """
    n = len(TIVs)
    assert (len(TIVs) == n) and (len(products) == n)
    def single(tiv, prod) : 
        return single_instance(tiv, prod, prem_fncs, price_threshold, cost_share)
    data_list = [*map(single, TIVs, products)]
    data_list_rows = [*map(dict_to_dfrow, data_list, range(n))]
    return pd.concat(data_list_rows, axis=0)

#### summary functions 
def calc_loss_ratio(simulation_data) : 
    gb=simulation_data.groupby('winner')[['winning_premium','claims_cost']].sum().reset_index()
    gb['lr'] = gb['claims_cost'] / gb['winning_premium']
    ug = gb.melt(id_vars=['winner'],value_vars=['winning_premium','claims_cost'],var_name='amount',value_name='dollars')
    ug = ug.merge(gb[['winner','lr']], left_on='winner',right_on = 'winner')
    fig = px.bar(ug, x="winner", y="dollars",
             color='amount', barmode='group',text='lr')
    fig.show()

## add more of these
def amount_good_bad_wl(simulation_data) : 
    """
    tally's up amount of good & bad selections by market & parsyl
    """
    df = simulation_data.copy()
    df['losing_case'] = np.where(df['claims_cost'] > df['winning_premium'],1,0)
    gb = df.groupby('winner')[['losing_case']].agg(['mean','sum','count']).reset_index()
    gb.columns = ['winner','pct_losing_cases','sum_losing_cases','count_all_cases']
    return gb

def wl_by_product(simulation_data) :
    pass
    
#### repeatable simulation code    
class SimulationExample() : 
    """
    reusable code to initiate a simulation given desired parameters
    and summarize simulation results with tables/plots
    allows you to run multiple decision functions on same data set
    """
    def __init__(self, n, random_state, gamma_shape=2.5, gamma_scale=2000000,
                product_list = None, product_dist = None, price_threshold = None, cost_share = None) :
        self.n = n
        self.seed = random_state
        self.rs = np.random.RandomState(seed=self.seed)
        self.gamma_shape=gamma_shape
        self.gamma_scale=gamma_scale
        self.TIVs = self.rs.gamma(self.gamma_shape, self.gamma_scale, size=n)
        if (product_list is None) and (product_dist is None) : 
            self.product_list = [*crop_dist.index]
            self.product_dist = crop_dist['adj_pct_value'].values
        else :
            self.product_list = product_list
            self.product_dist = product_dist
        self.products = self.rs.choice(self.product_list, size=self.n, replace=True, p=self.product_dist)
        if price_threshold is None : 
            self.price_threshold = price_threshold_fixed
        else : 
            self.price_threshold = price_threshold
        if cost_share is None : 
            self.cost_share = cost_share_fixed
        else : 
            self.cost_share = cost_share
        self.simulations = {}
        
    def create_simulation(self, name=None, prem_fncs=[None, None]) :
        """
        run a single simulation with given decision functions
        and log the result in object
        each call of this function will use the same TIV's and products
        but will use different functions
        """
        assert name is not None
        if len(self.simulations) > 0 : 
            assert name not in self.simulations.keys(), f"Name {name} already used"
        simulation_output = simulate_many(
            TIVs = self.TIVs, 
            products = self.products,
            prem_fncs = prem_fncs,
            price_threshold = self.price_threshold,
            cost_share = self.cost_share
        )
        simulation_dict = {
            'parsyl_function' : prem_fncs[0].__name__,
            'market_function' : prem_fncs[1].__name__,
            'simulation_data' : simulation_output
        }
        self.simulations[name] = simulation_dict
    
    def summarize_simulation(self, name) : 
        assert name in self.simulations.keys(), f"{name} not a valid simulation"
        data = self.simulations[name]['simulation_data']
        calc_loss_ratio(data)
        (amount_good_bad_wl(data)).display()
        
        
