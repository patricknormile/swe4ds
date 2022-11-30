# Databricks notebook source
import pandas as pd 
import numpy as np

# COMMAND ----------

policies_path = "/dbfs/FileStore/projects/users/mcantrell/loss_ratio/policies20221129.csv"
policy_df = pd.read_csv(policies_path)

claims_df = sql('select * from google_sheets.insurance_claim_record').toPandas()

# COMMAND ----------

start_date = pd.to_datetime('2022-01-01')
end_date = pd.to_datetime('2022-12-31')
curr_date = pd.to_datetime('2022-11-29')

# COMMAND ----------

# MAGIC %md 
# MAGIC 1. get earned premium for policies with any period in force during 2022
# MAGIC 2. calculate the premium earned from that policy during 2022

# COMMAND ----------

#idea lifted from https://stackoverflow.com/questions/9044084/efficient-date-range-overlap-calculation
def intersect_dateranges(start_1, end_1, start_2, end_2):
    max_start = max(start_1, start_2)
    min_end = min(end_1, end_2)
    if max_start <= min_end:
        delta = (min_end - max_start).days
        return(delta)
    else:
        return(0)

# COMMAND ----------

# clean policy date times and drop rows that are not data but notes 
policy_df['policy_start'] = policy_df['Policy Start Date'].apply(pd.to_datetime)
policy_df = policy_df[~policy_df['Policy Exp Date'].isnull()] 
def try_datetime(x): # there are a few 
    try:
        return(pd.to_datetime(x))
    except:
        return(np.nan)
policy_df['policy_end'] = policy_df['Policy Exp Date'].apply(try_datetime)
policy_df = policy_df[~policy_df['policy_end'].isnull()]

# COMMAND ----------

#calculate number of days of policy that lie between 2022-1-1 and now
policy_df['days_in_force'] = policy_df.apply(lambda row: 
                                            intersect_dateranges( start_1=row.policy_start
                                                                , end_1=row.policy_end
                                                                , start_2=start_date
                                                                , end_2=curr_date)
                                            , axis=1
                                            )


policy_df['policy_length_days'] = (policy_df.policy_end - policy_df.policy_start).apply(lambda x: x.days)
policy_df = policy_df[policy_df['policy_length_days'] > 0] #drop mistaken dates for now
#clean premium
policy_df = policy_df[~policy_df['Estimated Annual Premium'].isnull()]
policy_df['Estimated Annual Premium'] = policy_df['Estimated Annual Premium'].apply(lambda x: float(x.replace(',', '')))
policy_df['premium_per_day'] = policy_df.apply(lambda row: row['Estimated Annual Premium']/row.policy_length_days, axis=1)
policy_df['earned_premium'] = policy_df.apply(lambda row: row.days_in_force * row.premium_per_day, axis=1)
policy_df

# COMMAND ----------

earned_premium_ytd = policy_df.earned_premium.sum()
print(earned_premium_ytd)

# COMMAND ----------

# MAGIC %md # Losses 

# COMMAND ----------

claims_df = claims_df[~claims_df.client.isnull()]
net_losses_ytd = claims_df.net_claim_reserve_including_fees_costs_.sum()
net_losses_ytd

# COMMAND ----------

# MAGIC %md # Final Results

# COMMAND ----------

print('losses ', net_losses_ytd)
print('premium ', earned_premium_ytd)
print('loss ratio', net_losses_ytd / earned_premium_ytd)
