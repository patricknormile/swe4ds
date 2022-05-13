# Databricks notebook source
# MAGIC %md # Load Necessary Packages & Set global variables
# MAGIC 
# MAGIC Files will be stored in a global variable base_dbfs_path ("/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/global_insurance_v1")

# COMMAND ----------

import pandas as pd
import numpy as np 
import os
import geopandas as gpd
from collections import defaultdict
from shapely.geometry import Point
from pyspark.sql import SQLContext
from functools import reduce
from typing import List

from pyspark.sql.types import IntegerType, StringType, DoubleType, StructType, ArrayType, StructField, BooleanType, MapType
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

# MAGIC %md ### Custom Functions

# COMMAND ----------

def files_under(fp) : 
    """
    fp - path that starts with '/' 
    dbutils will precede path with dbfs:
    outputs all subdirectories/files contained in fp 
    """
    assert fp.startswith('/')
    fi_list = dbutils.fs.ls(fp)
    file_folder = [i.path for i in fi_list]
    return file_folder

print("files_under function loaded for exploring dbfs directories")

def unique_idx_spark (df, cols : List[str]) : 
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

print("unique_idx_spark function loaded for finding duplicate column combos in spark df")

def find_dups_pd (df, key : List[str]) : 
    df['counter'] = 1
    outdf = df[key + ['counter']].groupby(key, as_index=False).sum().sort_values('counter',ascending=False)
    outdf = outdf[outdf['counter'] > 1]
    return outdf

print("find_dups_pd function loaded for finding duplicate column combos in pandas df")
