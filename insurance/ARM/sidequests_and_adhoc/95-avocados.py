# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

from datetime import datetime
asset_path = public_dir('arm/assets')
clms_in = pd.read_parquet(os.path.join(asset_path,'arm_clms_mod_clean_parquet.parquet'))
shipments_in = pd.read_parquet(os.path.join(asset_path,'arm_shipments_mod_clean_parquet.parquet'))

avocado_clms = clms_in[clms_in['product']=='avocado']
clms_near_2021 = avocado_clms[avocado_clms['ETA POD:'].between(datetime(2020,11,15), datetime(2022,2,15))]
avocado_shipments = shipments_in[shipments_in['product']=='avocado']

# COMMAND ----------

from dbenv import public_url

side_q_path = public_dir('arm/assets/side_quest')
Path(side_q_path).mkdir()

avocado_shipments.to_csv(os.path.join(side_q_path, 'avocado_shipments.csv'),
                        index=False)

avocado_clms.to_csv(os.path.join(side_q_path, 'avocado_claims_all_years.csv'),
                   index=False)

clms_near_2021.to_csv(os.path.join(side_q_path, 'avocado_claims_near_2021.csv'),
                     index=False)

# COMMAND ----------

print(public_url('arm','assets','side_quest','avocado_shipments.csv'))
print(public_url('arm','assets','side_quest','avocado_claims_all_years.csv'))
print(public_url('arm','assets','side_quest','avocado_claims_near_2021.csv'))

# COMMAND ----------

print(public_url('arm','client_191','siniestro_2569','Claim+Letter.pdf'))
# add '+' to quote_plus safe in dbenv
