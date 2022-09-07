# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

active_dir = public_dir('arm/assets/active_learning')
with open(os.path.join(active_dir,'hand_picked_matches.pkl'), 'rb') as file : 
    matches = pickle.load(file)
with open(os.path.join(active_dir,'hand_picked_notmatches.pkl'), 'rb') as file : 
    notmatches = pickle.load(file)
with open(os.path.join(active_dir, 'hand_icked_random.pkl'), 'rb') as file : 
    random_nomatches = pickle.load(file)
print(matches)
print("\n")
print(notmatches)
print("\n")
print(random_nomatches)
