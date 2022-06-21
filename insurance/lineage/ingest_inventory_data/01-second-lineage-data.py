#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Jun 21 09:31:26 2022

@author: patricknormile
"""
import os, sys, pathlib
from pathlib import Path
import pandas as pd


def process_chunks(csv, chunksize=10**6, save_folder='', save_prefix='') : 
    i = 0
    for chunk in pd.read_csv(csv, chunksize=chunksize,
                                         low_memory=False) :
        save_path = os.path.join(save_folder, 
                                 save_prefix + '_' + str(i) + '.csv')
        chunk.to_csv(save_path, index=False)
        print(f"saved file {i}")
        i+=1

if __name__=='__main__' : 
    cwd_path = os.path.abspath('.')
    downloads_path = os.path.abspath('../Downloads')
    csv_file = 'parsyl_v2_20210601-20220620.csv'
    print('read file ',csv_file)
    csv_path = os.path.join(downloads_path, csv_file)
    doc_path = os.path.abspath('../Documents')
    save_folder = os.path.join(doc_path, 'lineage/linlineage_split')
    Path(save_folder).mkdir(parents=True, exist_ok=True)
    
    process_chunks(csv_path, chunksize=10**6, 
                   save_folder=save_folder, 
                   save_prefix='lineage_data')
