# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

primas = pd.read_excel(os.path.join(tables_dir,'primas.xlsx'),
                       sheet_name='Hoja1',).loc[1:26]
primas

# COMMAND ----------

client_info = pd.read_parquet(os.path.join(tables_dir,'client_info_table.parquet'))
client_info

# COMMAND ----------

def get_closest_names(a, bs, n=10) : 
    """
    lev_dist sorted to get top closest 10
    """
    dists = bs.apply(lambda x : lev_dist(a, x))
    dists_df = pd.concat([bs, dists], axis=1, ignore_index=True)
    dists_df.columns = ['name','distance']
    dists_df.sort_values('distance',inplace=True)
    if n is not None : 
        dists_df = dists_df.head(n)
    return dists_df['name'].values

# COMMAND ----------

primas_customers = primas['ASEGURADO'].values

compare = {}
for c in primas_customers : 
    compare[c] = get_closest_names(c, client_info['NOMBRE'])

# COMMAND ----------

compare
