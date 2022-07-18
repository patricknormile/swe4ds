# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

asset_path = public_dir('arm/assets')
clms_in = pd.read_pickle(os.path.join(asset_path, 'arm_clms_mod.pkl'))

# COMMAND ----------

horti = clms_in[(clms_in['CLIENTE']=='HORTIFRUT PERU S.A.C.') | (clms_in['CLIENTE']=='HORTIFRUT S.A')]

# COMMAND ----------

states=['Recupero','Finalizado']
cols = ['CLIENTE','ESTADO','NAVE','OPERADOR','MONTO RECLAMADO','MONTO RECUPERADO','POL:','POD:','Causa Probable:','Fruta:','Monto Siniestro:','Monto Recupero Cliente:',
       'Monto Recupero Operador:', 'Costo Inspeción:','Monto Operador:','Monto Aseguradora:','Costo Judicial:']
rename = ['client','status','ship','operator','amount reclaimed','amount recuperated','pol','pod','probable cause','goods','amount claimed','amount recovered client',
         'amount recovered operator','inspection cost','amount operator','amount insurer', 'judicial cost']
#horti[horti['ESTADO'].isin(states)][cols].rename(dict(zip(cols,rename)),axis=1).sample(10).to_csv(os.path.join(asset_path,'examples.csv'))

# COMMAND ----------

from dbenv import public_url
public_url('arm/assets','examples.csv')

# COMMAND ----------

#horti[horti['ESTADO'].isin(['Recupero'])][cols].rename(dict(zip(cols,rename)),axis=1).sample(5).to_csv(os.path.join(asset_path,'examples_recoup.csv'))

# COMMAND ----------

public_url('arm/assets','examples_recoup.csv')

# COMMAND ----------

x=horti[horti['Monto Operador:']>0].sample(5)[cols].rename(dict(zip(cols,rename)),axis=1)
x

# COMMAND ----------

x.to_csv(os.path.join(asset_path,'example_paid.csv'))
