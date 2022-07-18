# Databricks notebook source
# MAGIC %pip install geopy

# COMMAND ----------

# MAGIC %pip install modAL

# COMMAND ----------

# MAGIC %pip install beautifulsoup4

# COMMAND ----------

# MAGIC %pip install lxml

# COMMAND ----------

# MAGIC %pip install geopandas

# COMMAND ----------

# MAGIC %pip install tabula-py

# COMMAND ----------

# MAGIC %pip install googletrans==4.0.0-rc1

# COMMAND ----------

# MAGIC %pip install -U googlemaps

# COMMAND ----------

# MAGIC %pip install -U spacy

# COMMAND ----------

# MAGIC %pip install -U nltk

# COMMAND ----------

# MAGIC %pip install openpyxl

# COMMAND ----------

# MAGIC %md 
# MAGIC 
# MAGIC # Configure workspace
# MAGIC 
# MAGIC Path variables created in 
# MAGIC - base_dbfs_in_path = "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/arm_data/input_data"
# MAGIC - base_dbfs_save_path = "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/arm_data/saved_data"
# MAGIC - base_dbfs_model_path = "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/arm_data/models"

# COMMAND ----------

import pandas as pd
import numpy as np 
import os
import openpyxl
import geopandas as gpd
from collections import defaultdict
import pickle
from shapely.geometry import Point
from pyspark.sql import SQLContext
from itertools import product
from functools import reduce
from pyspark.sql.types import IntegerType, StringType, DoubleType, StructType, ArrayType, StructField, BooleanType
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
sns.set()

from pathlib import Path
import sys
import os
import re
sys.path.append(os.path.abspath('../../shared'))
from dbenv import db_name, project_dir, public_dir
tables_dir = public_dir('arm/tables')
asset_path = public_dir('arm/assets')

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
base_dbfs_in_path = "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/arm_data/input_data"
base_dbfs_save_path = "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/arm_data/saved_data"
base_dbfs_model_path = "/dbfs/FileStore/shared_uploads/pnormile@parsyl.com/arm_data/models"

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

def get_file_url_arm(file) : 
    s0 = "https://dbc-52ae8aa6-0ea9.cloud.databricks.com/" 
    s1 = "files/shared_uploads/pnormile@parsyl.com/arm_data/saved_data/" + file
    s2 = "?o=817889694835938"
    return s0 + s1 + s2

print('get_file_url_arm function loaded for exporting files in files/shared_uploads/pnormile@parsyl.com/saved_data')

switch_dbfs = lambda x : x.replace('/dbfs', 'dbfs:')
print('switch_dbfs function loaded for switching dbfs prefix path for parquet files')

from functools import lru_cache

def lev_dist(a, b):
    '''
    This function will calculate the levenshtein distance between two input
    strings a and b
    
    params:
        a (String) : The first string you want to compare
        b (String) : The second string you want to compare
        
    returns:
        This function will return the distnace between string a and b.
        
    example:
        a = 'stamp'
        b = 'stomp'
        lev_dist(a,b)
        >> 1.0
    '''
    
    @lru_cache(None)  # for memorization
    def min_dist(s1, s2):

        if s1 == len(a) or s2 == len(b):
            return len(a) - s1 + len(b) - s2

        # no change required
        if a[s1] == b[s2]:
            return min_dist(s1 + 1, s2 + 1)

        return 1 + min(
            min_dist(s1, s2 + 1),      # insert character
            min_dist(s1 + 1, s2),      # delete character
            min_dist(s1 + 1, s2 + 1),  # replace character
        )

    return min_dist(0, 0)
print('lev_dist function loaded for comparing string similarity')
