# Databricks notebook source
# MAGIC %md
# MAGIC # Introduction
# MAGIC 
# MAGIC Use this Economic Scenario Generator to show how better knowledge of commodity risk leads to more premium and a better loss ratio.
# MAGIC 
# MAGIC The scenarios are as follow:
# MAGIC 
# MAGIC 1. Parsyl knows the relative risk of different commodities and the market does not
# MAGIC 2. Parsyl knows the relative risk of different commodiites and the market has a hunch about the relative risk
# MAGIC 3. Same conditions as (2.), but Parsyl also knows the market's quote and will undercut the price if it is a good risk
# MAGIC 
# MAGIC This can be run as a standalone notebook or called with changed parameters

# COMMAND ----------

# MAGIC %md 
# MAGIC ## Workbook variables
# MAGIC 
# MAGIC  - Random State - random seed used for reproducability
# MAGIC  - No. Simulations - number of simulations to run. Use a large number (5k) to get a wide variety of premiums & products
# MAGIC  - Cost Share Fixed - Fixed cost share assumption that insurer will pay for claim (between 0 and 1)
# MAGIC  - Price Threshold Fixed - Threshold in which insured will prefer switching to Parsyl over market. If parsyl is (1 - threshold) times cheaper than market, insured will switch
# MAGIC  - Second Sim. Market Bias - Markets incliniation to how much higher/lower a given commidity is in terms of risk
# MAGIC      - Must be positive, if commidity is lower than average in price, market will adjust down
# MAGIC  - Second Sim. Market Bias stddev - Uncertainty that market has in terms of risk differential for given commodity
# MAGIC      - Markets risk estimate will be baseline * (1 + N(bias, uncertainty))
# MAGIC  - Third Sim. Parsyl Undercut - Amount Parsyl will undercut market if deemed a good risk/market pricing is too high
# MAGIC  - Simulation Name - Name the simulation so it can be saved in dbfs & recalled later

# COMMAND ----------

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
from functools import reduce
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

# MAGIC %sql
# MAGIC select * from prod_silver.arm_chile_peru_lhf_predictions

# COMMAND ----------

# MAGIC %md 
# MAGIC # Predictions 
# MAGIC 
# MAGIC Get predicted loss values from silver table
# MAGIC 
# MAGIC use these as basis for rating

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
product_level.display()
overall.display()

# COMMAND ----------

product_freq, overall_freq = product_level.toPandas(),overall.toPandas()
med_predicted = overall_freq['predicted_rate'].values[0] # need to weight by different amount

# COMMAND ----------

fig = px.bar(product_freq, x='product',y='predicted_rate')
fig.add_hline(y=med_predicted)
fig.show()

# COMMAND ----------

# MAGIC %md 
# MAGIC # Container size
# MAGIC Get container loss size & average value

# COMMAND ----------

loss_size = sql('select distinct product, expected_loss_size, est_price_per_container from prod_silver.arm_chile_peru_lhf_technical_rate').toPandas()
_ = loss_size.set_index('product').to_dict()
exp_loss_size = _['expected_loss_size']
price_per_container = _['est_price_per_container']

# COMMAND ----------

# MAGIC %md 
# MAGIC # Commidity distribution
# MAGIC 
# MAGIC based on tonnage shipped, not dollar amount
# MAGIC 
# MAGIC adjustment made to adjust by something in between flat average & tonnage weighted amount
# MAGIC 
# MAGIC data from https://www.fao.org/faostat/en/#data/QCL

# COMMAND ----------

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
crop_dist

# COMMAND ----------

assert product_freq.shape[0] == crop_dist.shape[0]
join_to_weight = product_freq.set_index('product').join(crop_dist)
assert join_to_weight.shape[0] == product_freq.shape[0]
middle_predicted = (join_to_weight['adj_pct_value'] * join_to_weight['predicted_rate']).sum()
fig = px.bar(product_freq, x='product',y='predicted_rate')
fig.add_hline(y=middle_predicted)
fig.show()

# COMMAND ----------

# MAGIC %md
# MAGIC Market share to loss ratio trade off
# MAGIC 
# MAGIC loss ratio to market share curve -  how much market share do we win on different price levels & how does that change loss ratio
# MAGIC 
# MAGIC market's curve?
# MAGIC 
# MAGIC what if their information is better/worse (market bias)
# MAGIC 
# MAGIC what if change target loss ratio?

# COMMAND ----------

# MAGIC %md 
# MAGIC 
# MAGIC 1. Parsyl vs market simulation
# MAGIC 
# MAGIC     a. Market uses their technical rate, we use our knowledge
# MAGIC     
# MAGIC     b. Some rules about when customer would let us win vs competition with certain rate difference
# MAGIC     
# MAGIC     c. Simulate a large number of these
# MAGIC     
# MAGIC     d. Input TAM as assumption
# MAGIC     
# MAGIC     e. See premium and LR we each collect
# MAGIC     
# MAGIC     f. Look at difference in profit
# MAGIC     
# MAGIC     g. Look into regions of winning/losing good/bad customers
# MAGIC     
# MAGIC 2. Show conceptual chart of how we can hold LR constant and drive GWP, or vice versa
# MAGIC 
# MAGIC     a. Though we don’t know exactly price sensitivity, we expect there to be a lift
# MAGIC     
# MAGIC Market has some wiggle room, but there comfort level moves differently than ours
# MAGIC 
# MAGIC 1. Establish technical rates for market & parsyl on commodities
# MAGIC 
# MAGIC 2. To turn these concrete numbers into concrete LR, GWP, we have to make some assumptions about customer price sensitivity
# MAGIC 
# MAGIC 3. There’s a conceptual image representing the above, but we don’t know the actual curves because we don’t know customer price sensitivity
# MAGIC 
# MAGIC 4. We can make some assumptions about price sensitivity, and run simulation (or closed calculation), together with TAM, to get concrete LR, GWP numbers for us & market

# COMMAND ----------

# MAGIC %md 
# MAGIC # First simulation 
# MAGIC 
# MAGIC Market does fixed price, Parsyl does preciser price
# MAGIC 
# MAGIC This assumes insurance policy covers total loss
# MAGIC 
# MAGIC may need to bring in gamma assumptions or cost share assumptions later because this is unrealistic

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
        
        

# COMMAND ----------

sim = SimulationExample(input_n, input_random_state)
sim.create_simulation(name='first',prem_fncs=[parsyl_premium_1, market_premium_1])
sim.summarize_simulation('first')

# COMMAND ----------

# MAGIC %md 
# MAGIC # Second simulation
# MAGIC 
# MAGIC for this simulation, the market has an inclination that the price should move in some direction (up/down) and is mostly correct on the direction

# COMMAND ----------

from functools import partial
def parsyl_premium_2(TIV, product) :
    """
    same as before
    """
    return parsyl_premium_1(TIV, product)

def market_premium_2(TIV, product, bias_mean=0., bias_std=0., random_state_obj = None) : 
    """
    market doesn't know exactly the loss rate, but knows roughly directionally the amount from mean
    their estimate is a random normal amount different than actual
    """
    assert bias_mean >= 0 and bias_std >= 0
    loss_rate = middle_predicted
    loss_rate_correct = product_lookup[product]
    bias = bias_mean if loss_rate_correct >= loss_rate else - bias_mean
    if random_state_obj is None : 
        adjust = np.random.normal(loc=bias, scale=bias_std,size=None)
    else :
        adjust = random_state_obj.normal(loc=bias, scale=bias_std, size=None)
    loss_rate_use = loss_rate_correct * adjust + loss_rate * (1 - adjust)
    return premium(TIV, product, loss_rate_use)

market_premium_2_use = partial(market_premium_2, bias_mean=market_bias_mean, bias_std=market_bias_std, random_state_obj=sim.rs)
market_premium_2_use.__name__ = 'market_premium_2'

# COMMAND ----------

sim.create_simulation(name='second',prem_fncs=[parsyl_premium_2, market_premium_2_use])
sim.summarize_simulation('second')

# COMMAND ----------

# MAGIC %md 
# MAGIC # Third simulation
# MAGIC 
# MAGIC Parsyl knows what market will offer & undercuts if it thinks it has a good price
# MAGIC 
# MAGIC it is necessary in this step to lock the market premium at every simulation so you are comparing the parsyl premium to what the market would generate

# COMMAND ----------

def market_premium_3(TIV, product) : 
    """
    same as before
    """
    return market_premium_2_use(TIV, product)

def parsyl_premium_3(TIV, product, undercut = 0.05, random_state_obj = None) : 
    """
    Parsyl knows what market will offer, so if they are too high, it will undercut by 
    a fixed percent (ex. 5%) if theirs is too high
    otherwise, offer same amount
    random_state_obj should be set to the random state of the current simulation for reproducibility
    (i.e. the same one used in market_premium_2_use)
    this will ensure parsyl will be working with the same premium
    """
    if random_state_obj is not None : 
        seed = random_state_obj.get_state()
    loss_rate = product_lookup[product]
    loss_market, prem_market = market_premium_2_use(TIV, product)
    if random_state_obj is not None : 
        random_state_obj.set_state(seed)
    loss_ref, prem_ref = parsyl_premium_2(TIV, product)
    undercut_market = 'Y' if prem_ref <= prem_market * (1-undercut) else 'N'
    if undercut_market == 'Y' : 
        return loss_ref, prem_market * (1 - undercut)
    else : 
        return loss_ref, prem_ref
    
parsyl_premium_3_use = partial(parsyl_premium_3, undercut = parsyl_undercut, random_state_obj=sim.rs)
parsyl_premium_3_use.__name__ = 'parsyl_premium_3'

# COMMAND ----------

sim.create_simulation(name='third',prem_fncs=[parsyl_premium_3_use, market_premium_3])
sim.summarize_simulation('third')

# COMMAND ----------

# MAGIC %md 
# MAGIC # Save Simulation Results
# MAGIC 
# MAGIC This allows you to call this notebook many times with different parameters & compare

# COMMAND ----------

# add inputs to object for tracking
simulation_inputs = {
'input_random_state':input_random_state,
'input_n':input_n,
'cost_share_fixed':cost_share_fixed,
'price_threshold_fixed':price_threshold_fixed,
'market_bias_mean':market_bias_mean,
'market_bias_std':market_bias_std,
'parsyl_undercut':parsyl_undercut,
'sim_name':sim_name
}
sim.simulation_inputs = simulation_inputs

# save
root_path = public_dir('fundraise')
save_path = os.path.join(root_path, sim_name)
Path(save_path).mkdir(exist_ok=True, parents=True)

with open(os.path.join(save_path, 'simulation_results_object.pkl'), 'wb') as file : 
    pickle.dump(sim, file, protocol=pickle.HIGHEST_PROTOCOL)
