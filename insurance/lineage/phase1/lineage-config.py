# Databricks notebook source
import pandas as pd
import numpy as np 
import os
from collections import defaultdict
import pickle
#from shapely.geometry import Point
from pyspark.sql import SQLContext
from itertools import product
from functools import reduce
from pyspark.sql import DataFrame
from pyspark.sql.types import IntegerType, StringType, DoubleType, StructType, ArrayType, StructField, BooleanType, FloatType
import matplotlib
import matplotlib.pyplot as plt
#import seaborn as sns
#sns.set()

from pathlib import Path
import sys
import os
import re

sys.path.append(os.path.abspath('../../../shared'))
from dbenv import db_name, project_dir, public_dir
import load_utils
from load_utils import RunMode
lineage_project_dir = public_dir('lineage')
lineage_project_dir_spark = lineage_project_dir.replace('/dbfs','dbfs:')

import nltk
nltk.download('punkt')
import spacy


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
pd.set_option('display.max_rows', 200)


pd.set_option('display.max_columns', None)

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


