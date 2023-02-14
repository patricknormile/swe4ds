# Databricks notebook source
# MAGIC %md
# MAGIC # Goal of this simulation
# MAGIC 
# MAGIC Want to find out how much revenue and profit will increase due to having a model like LHF.
# MAGIC  - With clear assumptions, how much will Parsyl win if it were a normal market competitor
# MAGIC  - Show how that changes with better access to data
# MAGIC  
# MAGIC Process for underwriting in broader market - known technical rate for broad commmodity categories, known loss history for potential client, underwriter bias
# MAGIC 
# MAGIC Parsyl advantage - above strategies plus better understanding of commodity loss rates

# COMMAND ----------

# MAGIC %run "./value-of-data-in-underwriting-utils"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Show how better access to data improves win rate given equal number of cases
# MAGIC 
# MAGIC Parsyl underwriters have this advantage over others 
# MAGIC ![plot](/files/projects/users/pnormile/fundraise/image/newplot__4_.png)
# MAGIC 
# MAGIC Without data - assume we will win 10% of cases we are shown
# MAGIC 
# MAGIC With data - assume we will gain extra cases if we have a compelling price
# MAGIC 
# MAGIC ### Key Assumptions:
# MAGIC  - Parsyl sees `Number of Potential Customers (Fruit)` in a year (default 100) and has a `Default Close Rate` (default 10%)
# MAGIC  - For a potential customer to transfer to Parsyl, Parsyl needs to offer a price `Price Threshold` better (default 10%)
# MAGIC    - Even then, there is a `Transfer Probability` (default 15%) chance they will actually switch
# MAGIC  - The distribution of fruit products that Parsyl sees is roughly equivalent to the worldwide production of fruits by weight
# MAGIC  - The distribution of TIV's by potential customer is Gamma(2.5, 10,000,000), which has a mean of 25,000,000
# MAGIC  - An appropriate premium rate is the loss rate derived from low hanging fruit divided by 5
# MAGIC    - This makes the premium close to a reasonable factor based on the TIV value (0.28%). This accounts for denials, plan design, and all other features that would be too difficult to model. The amount itself doesn't matter much, just that it is in the ballpark. 
# MAGIC    - It makes the average premium ~70k for a policy
# MAGIC 
# MAGIC ### Simulation Flow
# MAGIC 
# MAGIC First, a baseline is set by 
# MAGIC   - Generating potential clients distributed by the fruit categories & TIV values
# MAGIC   - Giving `Default Close Rate` to Parsyl as wins
# MAGIC   - Calculating a estimated premium based on the aggregate LHF loss rate
# MAGIC   
# MAGIC This gives an estimate for how Parsyl would do in the market if they behaved like any other insurer.
# MAGIC 
# MAGIC Next, Parsyl reconsiders their losses and offers a better price based on the product specific LHF loss rate.
# MAGIC   - If the price is attractive to the potential customer (at least `Price Threshold` lower than their current price), there is a chance they will switch to Parsyl (`Transfer Probability`)
# MAGIC   - Otherwise, they stay with their current insurer and nothing changes
# MAGIC   
# MAGIC The gains by product and in aggregate are calculated to show how much value the additional data/model provides based on these assumptions.

# COMMAND ----------

dbutils.widgets.text('w1','100', "Number of Potential Customers (Fruit)")
dbutils.widgets.text('w2','999999','Random Seed')
dbutils.widgets.text('w3','0.1',"Default Close Rate")
dbutils.widgets.text('w4', "0.1","Price Threshold")
dbutils.widgets.text('w5', "0.15","Transfer Probability")
dbutils.widgets.text('w6', '2.5', "Gamma Shape")
dbutils.widgets.text('w7', '10000000','Gamma Scale')
dbutils.widgets.text('w8', '5', 'LHF Adjustment')
n = int(dbutils.widgets.get("w1"))
seed = int(dbutils.widgets.get('w2'))
initial_close_rate = float(dbutils.widgets.get('w3'))
price_threshold = float(dbutils.widgets.get('w4'))
transfer_proba = float(dbutils.widgets.get('w5'))
gamma_shape = float(dbutils.widgets.get('w6'))
gamma_scale = float(dbutils.widgets.get('w7'))
LHF_adj = float(dbutils.widgets.get('w8'))
# These gamma distribution paramters lead to an average TIV of about 5,000,000
s = SimulationExample(n, seed, initial_close_rate, gamma_shape,gamma_scale,
                      price_threshold=price_threshold,rate_adjustment=LHF_adj)
s.run_second_simulation(transfer_probability=transfer_proba)
# First two tables - baseline simulation
s.summarize_initial()
# Next two tables - what happens if we can win more customers based on price
s.summarize_new()

# COMMAND ----------

s.calculate_gains()

# COMMAND ----------

# MAGIC %md 
# MAGIC ## Repeat with multiple seeds

# COMMAND ----------

rs = s.rs
def get_gains(repeats=100, 
              n=n, 
              initial_close_rate=initial_close_rate,
              price_threshold=price_threshold, 
              transfer_proba=transfer_proba) : 
    """
    repeat and find gains for many scenarios to see if consistent
    """
    tracker = [] 
    seeds = rs.randint(0, 2**32-1, size=repeats)
    for i in range(repeats) : 
        sim = SimulationExample(n, seeds[i], initial_close_rate, 2.5,2000000,price_threshold=price_threshold)
        s.run_second_simulation(transfer_probability=transfer_proba)
        out=[*s.calculate_gains().iloc[-1].values]
        out = [i, seeds[i]] + out
        tracker.append(out)
    gains = pd.DataFrame(tracker, columns=['iteration','seed','name','addtl_wins','increase_close_rate','addtl_premium'])
    return gains
gains_df = get_gains()
gains_df[['addtl_wins','increase_close_rate','addtl_premium']].describe()
