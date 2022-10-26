# Databricks notebook source
# MAGIC %md
# MAGIC # Goal
# MAGIC 
# MAGIC Show how increasing number of policies leads to decrease in uncertainty of loss ratio
# MAGIC 
# MAGIC Assume every policy is priced to 70% loss ratio. Show that the probability of being within 10% of loss ratio decreases with 1, 100, 1000, *n* policies.

# COMMAND ----------

import sys, os
sys.path
insurance = 'insurance/insurance_utils'
iterations = 0
while True : 
    insurance = '../' + insurance
    iterations += 1
    if os.path.exists(insurance) : 
        sys.path.append(os.path.abspath(insurance))
        break
    elif iterations > 100 : 
        raise ValueError()

# COMMAND ----------

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from risk_scale import Policies
import matplotlib.ticker as mtick
q = Policies(
    loss_ratio=np.array([0.7,0.7]), 
    loss_amount=np.array([200000,250000]),
    premium=np.array([1134.51,1141.02]),
    loss_likelihood=np.array([0.004,0.003])
)

def loss_ratio_output(lr, N,ax=None) : 
    """
    Create output with loss ratio stats
    """
    binwidth = {
        1:1,
        50:0.2,
        100:0.1,
        500:0.1,
        1000:0.1,
        10000:0.05
    }
    n = float(len(lr))
    n_gt_1 = float((lr > 1.).sum())
    pct_gt_1 = n_gt_1 / n
    avg_loss_ratio = np.mean(lr)
    sns.histplot(lr, ax=ax, binwidth=binwidth[N],stat='probability')
    title = f"N={N}\nPercent with loss ratio over 100% : {round(pct_gt_1*100,1)}%\nAverage loss ratio : {round(avg_loss_ratio*100,1)}%"
    if ax is not None : 
        ax.set_title(title)
        ax.set_xlabel('Loss Ratio')
        ax.set_ylabel('Frequency')
        xticks = mtick.PercentFormatter(1.)
        ax.xaxis.set_major_formatter(xticks)
    else : 
        plt.title(title)


# COMMAND ----------

# MAGIC %md 
# MAGIC #n = 1

# COMMAND ----------

p_1 = Policies(
    loss_ratio = [0.7],
    loss_amount=[200000],
    premium=[1151],
    loss_likelihood=[0.00389]
)
_,_,l_1 = p_1.simulate_losses()
loss_ratio_output(l_1,1)

# COMMAND ----------

# MAGIC %md #n=100

# COMMAND ----------

p_100 = Policies(
    loss_ratio = [0.7]*100,
    loss_amount=[200000]*100,
    premium=[1151]*100,
    loss_likelihood=[0.00389]*100
)
_,_,l_100 = p_100.simulate_losses()
loss_ratio_output(l_100,100)

# COMMAND ----------

# MAGIC %md #n=1000

# COMMAND ----------

p_1000 = Policies(
    loss_ratio = [0.7]*1000,
    loss_amount=[200000]*1000,
    premium=[1151]*1000,
    loss_likelihood=[0.00389]*1000
)
_,_,l_1000 = p_1000.simulate_losses()
loss_ratio_output(l_1000,1000)

# COMMAND ----------

# MAGIC %md #n=10,0000

# COMMAND ----------

p_10000 = Policies(
    loss_ratio = [0.7]*10000,
    loss_amount=[200000]*10000,
    premium=[1151]*10000,
    loss_likelihood=[0.00389]*10000
)
_,_,l_10000 = p_10000.simulate_losses()
loss_ratio_output(l_10000,10000)

# COMMAND ----------

# MAGIC %md
# MAGIC 
# MAGIC #Multiple Plots

# COMMAND ----------

ns = [1, 50, 100, 500,1000, 10000]
fig, ax = plt.subplots(nrows=3, ncols=2, figsize=(20,25),squeeze=False,facecolor='white')
fig.subplots_adjust(hspace=0.5)
for axi, n in zip(ax.ravel(), ns) : 
    p = Policies(
        loss_ratio = [0.7]*n,
        loss_amount=[200000]*n,
        premium=[1151]*n,
        loss_likelihood=[0.00389]*n
    )
    _,_,l = p.simulate_losses()
    loss_ratio_output(l,n,axi)
plt.show()

# COMMAND ----------


