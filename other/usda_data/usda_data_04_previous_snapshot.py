# Databricks notebook source
# MAGIC %md 
# MAGIC # This is a one-time run
# MAGIC 
# MAGIC On sep 30, I ran the web scraper part of this process & stored the .txt file content in a pickle file. This uses the commodity report functions to clean up those text files & put them in a pandas dataframe.

# COMMAND ----------

# MAGIC %run "./usda_data_config"

# COMMAND ----------

# MAGIC %run "./usda_data_commodity_report_functions"

# COMMAND ----------

dbutils.widgets.dropdown("redo","no",["no","yes"])
redo = dbutils.widgets.get("redo")=="yes"

# COMMAND ----------

if redo :
    now = 'Fri Sep 30  16:14:42 2022'
    with open(os.path.join(usda_asset_folder,'sep30volume.pkl'),'rb') as file : 
        track = pickle.load(file)
    data_collected = []    
    for i,v in enumerate(track) : 
        try : 
            data_ = parse_text_data(v)
        except : 
            raise ValueError(i)
        data_['link_name'] = 'unk'
        data_['time'] = now
        data_collected.append(data_)
    df = pd.concat(data_collected,axis=0)
    df.to_parquet(os.path.join(usda_table_path,'commodity_report_table_sep30'))
