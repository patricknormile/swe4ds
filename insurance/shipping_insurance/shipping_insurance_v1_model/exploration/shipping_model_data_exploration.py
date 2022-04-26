# Databricks notebook source
import pandas as pd
import numpy as np 
import os
import geopandas as gpd
from collections import defaultdict
from shapely.geometry import Point
from pyspark.sql import SQLContext
from functools import reduce

from pyspark.sql.types import IntegerType, StringType, DoubleType, StructType, ArrayType, StructField, BooleanType
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
sns.set()
import warnings
warnings.filterwarnings("ignore")
from pyspark.sql import functions as f
from pyspark.sql.functions import lit, col, udf
pd.set_option('max_rows', 200)


pd.set_option('display.max_columns', None)
base_dbfs_path = "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/global_insurance_v1"

# COMMAND ----------

# MAGIC %md #Mapping of ID's from Hubspot to Parsyl

# COMMAND ----------

link_path = os.path.join(base_dbfs_path,"hubspot_parsyl_names_ids.csv")
mapping_df = pd.read_csv(link_path)
mapping_df = mapping_df[~mapping_df['hubspot_id'].isna()][['hubspot_id','hubspot_name','hubspot_website','parsyl_company_id','parsyl_company_name']]

# COMMAND ----------

mapping_df.dtypes

# COMMAND ----------

mapping_df['hubspot_id'] = mapping_df['hubspot_id'].astype(np.int64)

# COMMAND ----------

mapping_df.sample(10)

# COMMAND ----------

def unique_idx_spark (df, cols) : 
    df_agg = (
        df
        .withColumn('counter', lit(1))
        .groupby(cols)
        .agg(
            f.sum('counter').alias('cnt')
        )
        .sort(col('cnt').desc())
        .filter(col('cnt') > 1)
    )
    
    return df_agg

def get_counts(df, field, limit=None) : 
    aggdf = unique_idx_spark(df, field) 
    aggpd = aggdf.toPandas()
    if limit is not None : 
        aggpd = aggpd.head(limit)
    
    print("\n"*3)
    print(f"Top values for {field}")
    print("\n")
    print(aggpd)

# COMMAND ----------

spark_deal = sqlContext.sql("select * from hubspot.deal")
flds_you_want = [x.name for x in spark_deal.schema.fields if isinstance(x.dataType, StringType) or isinstance(x.dataType, BooleanType)]
for fld in flds_you_want : 
    get_counts(spark_deal, fld, limit=20)

# COMMAND ----------

# MAGIC %md ### The data in hubspot is not populated for hardware sales, and we will need it
# MAGIC 
# MAGIC instead, rely on parsyl data for shipments

# COMMAND ----------


