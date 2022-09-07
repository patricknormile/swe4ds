# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

from pathlib import Path
import sys
import os
sys.path.append(os.path.abspath('../../shared'))
from dbenv import db_name, project_dir, public_dir
tables_dir = public_dir('arm/tables')
df_file_paths = pd.read_parquet(os.path.join(tables_dir, 'file_links_with_full_path.parquet'))
clm_adtl = pd.read_parquet(os.path.join(tables_dir, 'extract_additional_tables.parquet'))
clm_basic = pd.read_parquet(os.path.join(tables_dir, 'extract_tables_claims.parquet'))

# COMMAND ----------

clm_basic

# COMMAND ----------

clm_adtl

# COMMAND ----------

df_file_paths

# COMMAND ----------

clm_all=clm_basic.merge(clm_adtl, left_on='full_link',right_on='index')
clm_all[clm_all['ETA POD:'].str.contains('2021')]

# COMMAND ----------

clm_all.to_csv(os.path.join(tables_dir,'clms_all.csv'),index=False)
from dbenv import public_src, public_url
print(public_url('projects/arm/tables/clms_all.csv'))
public_url('projects','arm','tables','clms_all.csv')
public_url('')

# COMMAND ----------

workspace_url = 'https://dbc-52ae8aa6-0ea9.cloud.databricks.com'
environment='users/pnormile'
def export_url(project_name: str, *path: 'list[str]') :
    """
    This creates a url that can be entered in your browser to download a file from dbfs
    Note it may require user id added to end of url (format ?o=###############)
    """
    url_end = '/'.join(list(path)).replace(' ','%20')
    return f"{workspace_url}/files/projects/{environment}/{project_name}/{url_end}"
export_url('arm','tables','clms_all.csv')

# COMMAND ----------

os.path.abspath('.').split("/")[3]

# COMMAND ----------

# MAGIC %md # Hortifruit

# COMMAND ----------

horti = clm_all[(clm_all['CLIENTE']=='HORTIFRUT PERU S.A.C.') | (clm_all['CLIENTE']=='HORTIFRUT S.A')]
horti

# COMMAND ----------

horti['ACCIONES'].apply(lambda x : x.split('/')[2]).value_counts()

# COMMAND ----------

from dbenv import public_src, public_url
u = public_url('projects/arm/client_105/siniestro_1372/Final Survey Report.pdf')
import requests
from urllib.request import urlretrieve
#urlretrieve(u+'?o=817889694835938')
requests.get(u).url

# COMMAND ----------

/dbfs/FileStore/projects/users/pnormile/arm/client_105/siniestro_2004/BEL70321JE - Final Report.pdf
/dbfs/FileStore/projects/users/pnormile/arm/client_105/siniestro_2004/BEL70321JE - Final Report.pdf

# COMMAND ----------

dbutils.fs.ls("dbfs:/FileStore/projects/users/pnormile/arm/client_105/siniestro_2004")[1].name

# COMMAND ----------

u=export_url('arm','client_105','siniestro_2004','BEL70321JE - Final Report.pdf')

# COMMAND ----------

export_url('arm','client_105','siniestro_2004','Final+Survey+Report+.pdf')

# COMMAND ----------

old = 'dbfs:/FileStore/projects/users/pnormile/arm/client_105/siniestro_2004/Bill of Lading.pdf'
new = old.replace(' ','+')
dbutils.fs.cp(old,new)
dbutils.fs.rm(old)

# COMMAND ----------

dbutils.fs.help()

# COMMAND ----------

u+'?o=817889694835938'


# COMMAND ----------

#this works for some reason
"https://dbc-52ae8aa6-0ea9.cloud.databricks.com/files/projects/users/pnormile/arm/client_105/siniestro_1372/Factura.pdf?o=817889694835938"

# COMMAND ----------

urlretrieve("dbc-52ae8aa6-0ea9.cloud.databricks.com/files/projects/users/pnormile/arm/client_105/siniestro_1372/Final Survey Report.pdf")

# COMMAND ----------

# MAGIC %md # data counts

# COMMAND ----------

clm_all.ESTADO.value_counts()

# COMMAND ----------

clm_all['MONTO RECLAMADO'].value_counts(dropna=False)

# COMMAND ----------

(clm_all['MONTO RECLAMADO']=='').value_counts()

# COMMAND ----------

clm_all['MONTO RECLAMADO BLANK'] = clm_all['MONTO RECLAMADO']==''
clm_all['MONTO RECUPERADO BLANK'] = clm_all['MONTO RECUPERADO']==''
clm_all['Zero Siniestro'] = np.logical_or(clm_all['Monto Siniestro:'].isna(), clm_all['Monto Siniestro:']=='USD 0,00')
clm_all['Zero recupero cliente'] = np.logical_or(clm_all['Monto Recupero Cliente:'].isna() ,clm_all['Monto Recupero Cliente:']=='USD 0,00')
clm_all['Zero recupero operador'] = np.logical_or(clm_all['Monto Recupero Operador:'].isna(),clm_all['Monto Recupero Operador:']=='USD 0,00')
clm_all['Zero inspection cost'] = np.logical_or(clm_all['Costo Inspeción:'].isna(), clm_all['Costo Inspeción:']=='USD 0,00')
clm_all['Zero Operador cost'] = np.logical_or(clm_all['Monto Operador:'].isna(), clm_all['Monto Operador:']=='USD 0,00')
clm_all['Zero insurance cost'] = np.logical_or(clm_all['Monto Aseguradora:'].isna(), clm_all['Monto Aseguradora:']=='USD 0,00')
clm_all['Zero legal cost'] = (clm_all['Costo Judicial:']=='$0.00')

gf = ['ESTADO']
sf = ['MONTO RECLAMADO BLANK','MONTO RECUPERADO BLANK','Zero Siniestro','Zero recupero cliente','Zero recupero operador',
     'Zero inspection cost','Zero Operador cost','Zero insurance cost','Zero legal cost']
clm_all[gf+sf].groupby(gf).mean()

# COMMAND ----------

gf.append('source')
clm_all[gf+sf].groupby(gf).mean()

# COMMAND ----------

# MAGIC %md # Client level
# MAGIC 
# MAGIC Are each client on one page or do they appear on multiple pages? 

# COMMAND ----------

client_piv = pd.pivot_table(clm_all,
                           values='ESTADO',
                           index='CLIENTE',
                           columns='source',
                           aggfunc=len
                          ).reset_index()
client_piv['historical_populated'] = (~client_piv['historical'].isna())*1
client_piv['main_populated'] = (~client_piv['main'].isna())*1
client_piv['both_populated'] = client_piv[['historical_populated','main_populated']].min(axis=1)
client_piv['total'] = client_piv['historical'].fillna(0) + client_piv['main'].fillna(0)
client_piv.groupby(['both_populated','main_populated','historical_populated']).agg({'total':np.mean,'CLIENTE':'count'}).reset_index()
