# Databricks notebook source
# MAGIC %md # Configure workspace
# MAGIC 
# MAGIC Models are stored under "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_models" (base_dbfs_modelpath)
# MAGIC 
# MAGIC Tables stored uner "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/" (base_dbfs_path)
# MAGIC 
# MAGIC Helper function 'files_under' created. Run help(files_under) for info

# COMMAND ----------

# MAGIC %pip install geopandas

# COMMAND ----------

# MAGIC %pip install xgboost

# COMMAND ----------

# MAGIC %pip install scikit-optimize

# COMMAND ----------

# MAGIC %pip install mlflow

# COMMAND ----------

# MAGIC %pip install hyperopt

# COMMAND ----------

# MAGIC %pip install scikit-survival

# COMMAND ----------

# MAGIC %pip install lifelines

# COMMAND ----------

# MAGIC %pip install jinja2==3.0.0

# COMMAND ----------

# MAGIC %pip install eli5

# COMMAND ----------

import pandas as pd
import numpy as np 
import os
import geopandas as gpd
from collections import defaultdict
import pickle
from shapely.geometry import Point
from pyspark.sql import SQLContext
from functools import reduce
import mlflow
import mlflow.sklearn
import mlflow.xgboost
mlflow.sklearn.autolog()
mlflow.xgboost.autolog()

from functools import reduce
from pyspark.sql.types import IntegerType, StringType, DoubleType, StructType, ArrayType, StructField, BooleanType
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
sns.set()

parsyl_blue = '#29ACF0'
dark_navy = '#063554'
charcoal_blue = '#42718D'
goldenrod = '#FCD873'
colors = [parsyl_blue,dark_navy,charcoal_blue,goldenrod]
matplotlib.rcParams['axes.prop_cycle'] = matplotlib.cycler(color=colors) 

import warnings
warnings.filterwarnings("ignore")
from pyspark.sql import functions as f
from pyspark.sql.window import Window
from pyspark.sql.functions import lit, col, udf
pd.set_option('max_rows', 200)


pd.set_option('display.max_columns', None)

base_dbfs_modelpath = "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/carrier_models"
base_dbfs_path = "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com"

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

def get_file_url_carrier(file) : 
    s0 = "https://dbc-52ae8aa6-0ea9.cloud.databricks.com/" 
    s1 = "files/shared_uploads/pnormile@parsyl.com/carrier_models/" + file
    s2 = "?o=817889694835938"
    return s0 + s1 + s2

print('get_file_url_carrier function loaded for exporting files in files/shared_uploads/pnormile@parsyl.com/carrier_models')
