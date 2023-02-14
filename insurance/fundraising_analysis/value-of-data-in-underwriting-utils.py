# Databricks notebook source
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
product_lookup = product_freq.set_index('product').to_dict()['predicted_rate']

# COMMAND ----------

class SimulationExample() : 
    """
    repeatable simulation based on a random state
    n - number of potential policies
    random_state - integer for random seed
    default_win_pct - percentage of wins in base simulation
    gamma_shape - parameter for simulating TIV values for potential customers
    gamma_scale - parameter for simulating TIV values for potential customers
    product_list - list of potential products
    product_dist - distribution of products in global market
    price_threshold - how much lower does price need to be in second simulation to convince customer to change (not guaranteed)
    rate_adjustment - how much to adjust the LHF rate by dividing
    """
    def __init__(self, n, random_state, default_win_pct, gamma_shape=2.5, gamma_scale=2000000,
                product_list = None, product_dist = None, price_threshold = None, rate_adjustment = None) :
        """
        initial rate is predicted loss rate divided by 5 - this seems to give a reasonable premium
        
        """
        self.n = n
        self.seed = random_state
        self.win_pct = default_win_pct
        self.rs = np.random.RandomState(seed=self.seed)
        self.gamma_shape=gamma_shape
        self.gamma_scale=gamma_scale
        self.TIVs = self.rs.gamma(self.gamma_shape, self.gamma_scale, size=self.n)
        if (product_list is None) and (product_dist is None) : 
            self.product_list = [*crop_dist.index]
            self.product_dist = crop_dist['adj_pct_value'].values
        else :
            self.product_list = product_list
            self.product_dist = product_dist
        self.products = self.rs.choice(self.product_list, size=self.n, replace=True, p=self.product_dist)
        if price_threshold is None : 
            self.price_threshold = 0.1#price_threshold_fixed
        else : 
            self.price_threshold = price_threshold
        if rate_adjustment is None : 
            self.rate_adjustment = 5.
        else : 
            self.rate_adjustment = rate_adjustment
        self.initial_wins = sorted(self.rs.choice(np.arange(self.n), int(self.n * self.win_pct), replace=False)) 
        wl = np.zeros(self.n)
        wl[self.initial_wins] = 1.
        self.win_loss = wl
        self.initial_rate = np.array([middle_predicted / self.rate_adjustment]*self.n) # price divided by 5 to make a realistic premium amount
        self.premium = self.TIVs * self.initial_rate
        data = {
            'win':self.win_loss, 
            'product':self.products, 
            'initial_rate':self.initial_rate,
            'TIV':self.TIVs, 
            'est_premium':self.premium
        }
        self.initial_simulation = pd.DataFrame(data)
        
    def summarize_initial(self) : 
        df1 = self.initial_simulation.groupby('win',as_index=False).\
            agg({'product':'count','TIV':'sum','est_premium':'sum'})
        total = df1['product'].sum()
        df1['pct_wins'] = df1['product'] / total
        df2 = self.initial_simulation.groupby(['win','product'],as_index=False).\
            agg({'TIV':['count','sum'],'est_premium':'sum'}).sort_values([('product',''),('win','')])
        prod_lookup = df2.groupby([('product','')])[[('TIV','count')]].sum().to_dict()[('TIV','count')]
        df2['pct_wins_product'] = df2[('TIV','count')] / df2[('product','')].replace(prod_lookup).astype(float)
        df1.display()
        df2.display()

    def run_second_simulation(self, transfer_probability=0.2) : 
        """
        transfer_probability - how likely is a potential customer to switch if the new premium offered is lower than 
        the previous premium * (1 - threshold)
        
        new premium calculated as product specific rate from LHF divided by 5 to make it to a reasonable premium rate (same as before)
        """
        self.new_rate = np.array([product_lookup[x] / self.rate_adjustment for x in self.products])
        self.second_simulation = self.initial_simulation.copy()
        self.second_simulation['new_rate'] = self.new_rate
        self.second_simulation['new_premium'] = self.second_simulation['new_rate'] * self.second_simulation['TIV']
        self.second_simulation['new_win'] = np.where(
            (self.second_simulation['win'] == 0) & (self.second_simulation['new_premium'] <= self.second_simulation['est_premium'] * (1-self.price_threshold)),
            self.rs.choice([1.,0.],size=self.n,p=[transfer_probability,1-transfer_probability]),
            self.second_simulation['win']
        )
        self.second_simulation['est_new_premium'] = np.where(
            self.second_simulation['new_win']==1.,
            self.second_simulation['new_premium'],
            self.second_simulation['est_premium']
        )
    def summarize_new(self) : 
        df1=self.second_simulation.groupby('new_win',as_index=False).\
            agg({'product':'count','TIV':'sum','est_new_premium':'sum'})
        total = df1['product'].sum()
        df1['pct_wins'] = df1['product'] / total
        df2=self.second_simulation.groupby(['new_win','product'],as_index=False).\
            agg({'TIV':['count','sum'],'est_new_premium':'sum'}).sort_values([('product',''),('new_win','')])
        prod_lookup = df2.groupby([('product','')])[[('TIV','count')]].sum().to_dict()[('TIV','count')]
        df2['pct_wins_product'] = df2[('TIV','count')] / df2[('product','')].replace(prod_lookup).astype(float)
        df1.display()
        df2.display()
        
    def calculate_gains(self) : 
        df1,df2 = self.initial_simulation.copy(), self.second_simulation.copy()
        n_1,n_2 = df1[df1['win']==1].shape[0], df2[df2['new_win']==1].shape[0]
        N_1,N_2 = df1.shape[0], df2.shape[0]
        prem_1, prem_2 = df1[df1['win']==1]['est_premium'].sum(), df2[df2['new_win']==1]['est_new_premium'].sum()
        
        sims = ['first','second', 'change']
        count_wins = [n_1,n_2, n_2-n_1]
        close_rate = [n_1 / float(N_1), n_2 / float(N_2),(n_2 / float(N_2))-(n_1 / float(N_1))]
        premiums = [prem_1,prem_2, prem_2-prem_1]
        
        data = {'name':sims,'wins':count_wins,'close_rate':close_rate,'premium':premiums}
        self.gains = pd.DataFrame(data)

        return self.gains
