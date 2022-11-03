# Databricks notebook source
# MAGIC %pip install bs4

# COMMAND ----------

import time
import requests
from datetime import datetime
import pandas as pd
import numpy as np
import re
import os, sys
#import openpyxl
class RepoException(BaseException) : pass
from pathlib import Path
import json
import urllib
from urllib.parse import urljoin
import pickle
import bs4
from bs4 import BeautifulSoup as bs
from urllib.request import urlretrieve

shared = 'shared'
iterations = 0
while True : 
    shared = '../' + shared
    iterations += 1
    if os.path.exists(shared) : 
        sys.path.append(os.path.abspath(shared))
        break
    elif iterations > 100 : 
        RepoException("Shared directory not found")

from dbenv import db_name, project_dir, public_dir, table_path

usda_asset_folder = project_dir('usda')
usda_table_path = table_path('usda')
Path(usda_asset_folder).mkdir(exist_ok=True, parents=True)
Path(usda_table_path).mkdir(exist_ok=True, parents=True)


def get_xlsx_file_from_page(url, save_name, file_ext) : 
    """
    retrieve a file from page (only works if there is one kind of file of that format)
    save it in dbfs
    """
    site_content = requests.get(url).content
    soup = bs(site_content, 'html.parser')
    files = [x.get('href') for x in soup.find_all('a') if file_ext in x.get('href')]
    assert len(files) == 1, 'more than one file, this function will not work'
    file = files[0] 
    file_url = urllib.parse.quote(urljoin(url, file),safe=':?=/')
    assert save_name.endswith(file_ext), 'add extension to save_name'
    save_loc = os.path.join(usda_asset_folder, save_name)
    try :
        urlretrieve(file_url, save_loc)
    except : 
        raise ValueError(f"Unable to save {save_loc}")
    return save_loc


