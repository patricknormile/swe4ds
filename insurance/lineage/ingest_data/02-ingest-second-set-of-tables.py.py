# Databricks notebook source
# MAGIC %run "./lineage_config"

# COMMAND ----------

def to_float(x) :
    try :
        return float(x)
    except :
        pass

# COMMAND ----------

if __name__ == '__main__' :
    files = [x for x in files_under(tables_dbfs_path[5:]) if 'lineage_data_' in x]
    dfs = [pd.read_csv(x.replace('dbfs:','/dbfs')) for x in files]
    df_all = pd.concat(dfs, axis=0)
    time_cols = ['received_datetime', 'shipped_datetime']
    df_all[time_cols] = df_all[time_cols].apply(pd.to_datetime)
    temp_cols = [x for x in df_all.columns if 'temperature' in x]
    df_all[temp_cols] = df_all[temp_cols].apply(lambda x : x.apply(to_float), axis=0)
    str_cols = df_all.select_dtypes('object').columns
    df_all[str_cols] = df_all[str_cols].astype(str)
    spark_df = spark.createDataFrame(df_all)
    permanent_table_name = "parsyl.prod_bronze.lineage_inventory"
    spark_df.write.format("delta").mode('overwrite').option('overwriteSchema', 'true').saveAsTable(permanent_table_name)
