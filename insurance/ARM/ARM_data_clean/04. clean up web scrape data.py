# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

from pathlib import Path
import sys
import os
import re
sys.path.append(os.path.abspath('../../shared'))
from dbenv import db_name, project_dir, public_dir
tables_dir = public_dir('arm/tables')
df_file_paths = pd.read_parquet(os.path.join(tables_dir, 'file_links_with_full_path.parquet'))
clm_adtl = pd.read_parquet(os.path.join(tables_dir, 'extract_additional_tables.parquet'))
clm_basic = pd.read_parquet(os.path.join(tables_dir, 'extract_tables_claims.parquet'))

# COMMAND ----------

clm_all=clm_basic.merge(clm_adtl, left_on='full_link',right_on='index')

# COMMAND ----------

dollar_fields = [x for x in clm_all.columns if 'monto' in x.lower() or 'costo' in x.lower()]
def replace_field(x:str) : 
    cj_re = '^\$((\d{1,3}.|)\d{1,3}.|)\d{1,3}.\d{2}$'
    oth_re = '^USD ((\d{1,3}.|)\d{1,3}.|)\d{1,3},\d{2}$'
    if x is None : 
        return ''
    elif re.match(cj_re, x) is not None : 
        newx = x.replace('$','').replace('.',',')
        newx = '.'.join([newx[:-3],newx[-2:]])
        newx = newx.replace(',','')        
        return newx
    elif re.match(oth_re, x) is not None : 
        newx = x.replace('USD ','').replace('.',',')
        newx = '.'.join([newx[:-3],newx[-2:]])
        newx = newx.replace(',','')
        return newx
    elif x == '' : 
        return '' 
    else :
        raise Exception(f'Unknown format {x}')
        
clm_all[dollar_fields] = clm_all[dollar_fields].apply(lambda x : x.apply(replace_field), axis=0)
clm_all[dollar_fields] = clm_all[dollar_fields].apply(lambda x : x.replace('',np.nan).astype(float), axis=0)

# COMMAND ----------

clm_all.sample(5)

# COMMAND ----------

class OutOfBoundsDatetime(Exception) : pass
import logging
other_number_fields, date_fields = ['Cajas:','Kilos:'],[x for x in clm_all.columns if 'fecha' in x.lower() or 'eta ' in x.lower()]
clm_all[other_number_fields] = clm_all[other_number_fields].apply(lambda x : x.astype(float), axis=0)
def to_dt(x) : 
    try : 
        if x != 'No Registra' :
            try : 
                return pd.to_datetime(x, format='%d/%m/%Y')
            except  : 
                logging.warning(f"{x} did not parse")
        else : 
            return pd.NaT
    except OutOfBoundsDatetime : 
        return pd.to_datetime('01/01/2024')

clm_all[date_fields] = clm_all[date_fields].apply(lambda x : x.apply(to_dt), axis=0)

# COMMAND ----------

clm_all[date_fields].isna().sum()

# COMMAND ----------

clm_all.dtypes

# COMMAND ----------

clm_all.to_csv(os.path.join(tables_dir,'all_claims_info.csv'),
              index=False,encoding='utf-8-sig')
clm_all.to_pickle(os.path.join(tables_dir,'all_claims_info.pkl'))

# COMMAND ----------

from dbenv import public_url
public_url(tables_dir, 'all_claims_info.csv')
