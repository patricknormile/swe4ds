# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

base_page = "http://www.arm.ariskm.com/login"
root_page = 'http://www.arm.ariskm.com/'

user = 'bhubbard@parsyl.com'
pwd = '123456'

import requests, json, re
from lxml import html
import urllib
from urllib.parse import urljoin
import bs4
from bs4 import BeautifulSoup as bs

from pathlib import Path
import sys
import os
sys.path.append(os.path.abspath('../../shared'))
from dbenv import db_name, project_dir, public_dir

payload = {'email':user, 'password':pwd}

session_requests = requests.session()
result = session_requests.get(base_page)

tree = html.fromstring(result.text)

# COMMAND ----------

from pathlib import Path

private_path, public_path = project_dir('arm'), public_dir('arm')
try : 
    Path(public_path).mkdir(parents=True, exist_ok=False)
except FileExistsError : 
    print('space exists')

try : 
    Path(private_path).mkdir(parents=True, exist_ok=False)
except FileExistsError :
    print('space exists')

# COMMAND ----------

tables_dir = public_dir('arm/tables')
try :
    Path(tables_dir).mkdir(parents=True, exist_ok=False)
except FileExistsError :
    print('space exists')

# COMMAND ----------

# MAGIC %md
# MAGIC # Start session

# COMMAND ----------

# from https://curlconverter.com/
import requests

cookies = {
    'active': 'true',
    'index': 'false',
    '_arm_reload_session': 'QXNaMnFDRkxqWGFFUkVzcFVlNHBnaDExdjBDWC9mWlVLOWxMekY0RE9CRXNLOGR5NXYzdU43Q0pQSDhvaUZ2YjdvdjlLMDZEc2JFVEpyZ0kvRDJqY3A2YzZRQ2Fkc01pZ3VKQUJJbHRzMVhNL1BBS0thbkJCUE10VllkZDJLQWZaWElNUk5tWkRtUVpTcjdKckdwVUtWcU00eVNlR1FjcVgwRW1KVDRWK1g2T0V5RmNpYjIxTzVwemNaRlFPNXNVbE9ydXNhYzd0Yk1VbStrMElTTmc1TmVSNGU2YmVVdGxRb2Z4aUlBMExIT0JhL3FSSi84bjlhSWlxa0ZlM08xbVllUU05UnJ2OHNVZ0N5K3NVNnBRV0E9PS0tenZYYkFlV250c1kvOVIzeWwwYVNWZz09--66830edecab091c852581b9cc21e05fb75a2c176',
}

headers = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
    'Accept-Language': 'en-US,en;q=0.9',
    'Cache-Control': 'max-age=0',
    'Connection': 'keep-alive',
    # Requests sorts cookies= alphabetically
    # 'Cookie': 'active=true; index=false; _arm_reload_session=QXNaMnFDRkxqWGFFUkVzcFVlNHBnaDExdjBDWC9mWlVLOWxMekY0RE9CRXNLOGR5NXYzdU43Q0pQSDhvaUZ2YjdvdjlLMDZEc2JFVEpyZ0kvRDJqY3A2YzZRQ2Fkc01pZ3VKQUJJbHRzMVhNL1BBS0thbkJCUE10VllkZDJLQWZaWElNUk5tWkRtUVpTcjdKckdwVUtWcU00eVNlR1FjcVgwRW1KVDRWK1g2T0V5RmNpYjIxTzVwemNaRlFPNXNVbE9ydXNhYzd0Yk1VbStrMElTTmc1TmVSNGU2YmVVdGxRb2Z4aUlBMExIT0JhL3FSSi84bjlhSWlxa0ZlM08xbVllUU05UnJ2OHNVZ0N5K3NVNnBRV0E9PS0tenZYYkFlV250c1kvOVIzeWwwYVNWZz09--66830edecab091c852581b9cc21e05fb75a2c176',
    'If-None-Match': 'W/"3f15a9c321245e89c47b275d08e4d090"',
    'Referer': 'http://www.arm.ariskm.com/clients/102/sinisters',
    'Upgrade-Insecure-Requests': '1',
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/102.0.5005.61 Safari/537.36',
}

response = requests.get('http://www.arm.ariskm.com/', cookies=cookies, headers=headers, verify=False)
response

# COMMAND ----------

def get_soup(url) : 
    response = requests.get(url, cookies=cookies, headers=headers, verify=False)
    soup = bs(response.content, 'html.parser')
    return soup
  
def get_last_table(soup) : 
    return pd.read_html(str(soup.find_all('table',attrs={'class':"display t-sinister table table-hover"})[-1]))[-1]

# COMMAND ----------

# MAGIC %md
# MAGIC # Clients

# COMMAND ----------

# MAGIC %md # Web Scrape Claims

# COMMAND ----------

def get_table_page(page) : 
    """
    create a pandas dataframe from a 
    """
    soup = get_soup(page).find('table', attrs={'class':'display t-sinister table table-hover'})
    ch = [*soup.children]
    thead = ch[1]
    tbody = ch[3]
    colnames = col_names_from_thead(thead)
    data = table_data_from_tbody(tbody)
    df = pd.DataFrame(data, columns=colnames)
    return df

def col_names_from_thead(thead) : 
    """
    extract column names - every other entry in children is \n
    """
    list_ths = [*[*thead.children][1].children]
    n = len(list_ths)
    out = [x.text.replace('\n','') for x in list_ths[1:n:2]]
    return out

def get_link(td) : 
    if type(td) == bs4.element.Tag : 
        td_ch = [*td.children]
        n_ch = len(td_ch)
        td_new = td_ch[1:n_ch:2]
        for x in td_new : 
            try : 
                attrs = x.attrs
                if 'href' in attrs and 'data-method' not in attrs : 
                    return attrs['href']
            except : pass
        
def table_data_from_tbody(tbody, fnc=get_link) : 
    """
    get table data
    """
    ch = [*tbody.children]
    nrow_ch = len(ch)
    rows = ch[1:nrow_ch:2]
    nrow_actual = len(rows)
    row_ch = [[*x.children] for x in rows]
    
    return [column_data_from_row(x, fnc) for x in row_ch]

def column_data_from_row(row,fnc=get_link) : 
    """
    extract the data <td></td> tags from individual <tr></tr>
    """
    n_in = len(row)
    new_row = [extraction(x,fnc) for x in row[1:n_in:2]]
    return new_row


def extraction(td, fnc=get_link) : 
    out = fnc(td)
    if out is None : 
        out = td.text.replace('\n','')
    return out

# COMMAND ----------

# MAGIC %md # Home page (siniestros global)

# COMMAND ----------

page_main = 'http://www.arm.ariskm.com/siniestro_global'
global_pages = [page_main] + [f"http://www.arm.ariskm.com/siniestro_global?page={i}" for i in range(2,49)]
dfs_main = [get_table_page(x) for x in global_pages]

# COMMAND ----------

# MAGIC %md # Historicos 

# COMMAND ----------

page_historical = 'http://www.arm.ariskm.com/historial_siniestros'
page_historicals = [page_historical] + [f"http://www.arm.ariskm.com/historial_siniestros?page={i}" for i in range(2,60)]
dfs_historical = [get_table_page(x) for x in page_historicals]

# COMMAND ----------

# MAGIC %md # Check schemas

# COMMAND ----------

[*map(lambda x : x.shape, dfs_main)]

# COMMAND ----------

[*map(lambda x : x.shape, dfs_historical)]

# COMMAND ----------

df_main = pd.concat(dfs_main, axis=0)
assert df_main['ACCIONES'].isna().sum() == 0
df_historical = pd.concat(dfs_historical, axis=0)
assert df_historical['ACCIONES'].isna().sum() == 0
assert (df_main.columns == df_historical.columns).all()
df_main['source'] = 'main'
df_historical['source'] = 'historical'
df_all = pd.concat([df_main, df_historical], axis=0)
df_all.shape

# COMMAND ----------

# MAGIC %md ### Save table

# COMMAND ----------

save_again = False

# COMMAND ----------

df_all['full_link'] = df_all['ACCIONES'].apply(lambda x : urljoin(root_page, x))
if save_again :
    all_tables_path = os.path.join(tables_dir, 'extract_tables_claims.parquet')
    df_all.to_parquet(all_tables_path)

# COMMAND ----------

# MAGIC %md # Table data for claim link

# COMMAND ----------

def get_table_claim(claim_url) : 
    soup = get_soup(claim_url)
    table_datos = soup.find('table', {'class':'table table-hover tabla-datos'})
    table_out = pd.read_html(str(table_datos))[0].set_index(0).T
    assert table_out.shape[0] == 1, f"has {table_out.shape[0]} rows and needs to be 1 row"
    table_out.index = [claim_url]
    return table_out
ex_url = 'http://www.arm.ariskm.com/clients/13/sinisters/63'
get_table_claim(ex_url)

# COMMAND ----------

def create_adtl_data(urls) : 
    dfs = []
    for url in urls : 
        tdf = get_table_claim(url)
        dfs.append(tdf)
        del tdf
    df = pd.concat(dfs, axis=0)
    return df
all_urls = [*df_all['full_link'].values]
if save_again : 
    # takes ~0.5-1 hours
    df_adtl = create_adtl_data(all_urls)
    cols = df_adtl.columns
    new_cols = [x if type(x) == str else 'nan' for x in cols]
    df_adtl.columns = new_cols
    df_adtl.drop('nan', axis=1, inplace=True)
    adtl_table = df_adtl.reset_index()
    adtl_table_path = os.path.join(tables_dir, 'extract_additional_tables.parquet')
    adtl_table.to_parquet(adtl_table_path)    

# COMMAND ----------

# MAGIC %md # Get Document links
# MAGIC 
# MAGIC scan each page & collect document links and table data

# COMMAND ----------

get_soup(ex_url).find_all('table', attrs={'class':'table table-hover tabla-inspeccion'})

# COMMAND ----------

def get_table_link_data(url) : 
    """
    Get the soup of a claim & client (slow) (could speed up by querying client tables first)
    create a path to save files in
    gather all urls pointing to files to be parsed later
    output dataframes found from 
    """
    soup = get_soup(url).find_all('table', attrs={'class':'table table-hover tabla-inspeccion'})
    dfs_link, dfs_nolink = [],[]
    client,claim = create_client_dir_names(url)
    save_path = public_dir(f'arm/client_{client}/siniestro_{claim}')
    Path(save_path).mkdir(parents=True, exist_ok=True)
    client_url = url[:url.find('/sinisters')]
    client_soup = get_soup(client_url)
    client_name = client_soup.find('div', attrs={'class':'col-md'}).text.replace('\n','')
    for i,t in enumerate(soup) : 
        df = soup_table_extract(t)
        section_name = t.parent.parent.parent.parent.parent['id']
        df['section'] = i
        df['section_name'] = section_name
        df['client_name'] = client_name
        df['client'] = client
        df['claim'] = claim
        df['save_path'] = save_path
        if (~(df['link']=='')).any() : 
            dfs_link.append(df)
        elif df.shape[0] > 0: 
            dfs_nolink.append(df)
    try : 
        out_df_link = pd.concat(dfs_link, axis=0)
    except ValueError : 
        out_df_link = pd.DataFrame()
    try : 
        out_df_nolink = pd.concat(dfs_nolink, axis=0)
    except ValueError : 
        out_df_nolink = pd.DataFrame()
    return out_df_link, out_df_nolink

def soup_table_extract(soup_sub) : 
    """
    create a df from a beatiful soup table tag
    """
    ch = [*soup_sub.children]
    head = ch[1]
    body = ch[3]
    colnames = col_names_from_thead(head)
    data = table_data_from_tbody(body, get_link_new)
    if colnames[-1] == '' : 
        colnames[-1] = 'link'
    link_data = pd.DataFrame(data, columns = colnames)
    return link_data



def get_link_new(td) : 
    '''
    get the link from a table with expected format
    '''
    if type(td) == bs4.element.Tag : 
        td_ch = [*td.children]
        n_ch = len(td_ch)
        td_new = td_ch[1:n_ch:2]
        for x in td_new : 
            try : 
                attrs = x.attrs
                if ('href' in attrs) and ('target' in attrs) and (attrs['target'] == "_blank") and 'data-method' not in attrs: 
                    return attrs['href']
            except : pass

def create_client_dir_names(url) : 
    """
    extract client & claim from url
    """
    splitlist = url[len(root_page):].split('/')
    assert len(splitlist) == 4, 'url not breakable into 4 parts'
    assert splitlist[0] == 'clients', 'not right format'
    assert splitlist[2] == 'sinisters', 'not right format'
    return splitlist[1], splitlist[3]


def assemble_tables(url_list, granularity=75) : 
    """
    loop through list of links creating directories & storing link paths to request
    doesn't open the files, that will be next step
    """
    n = len(url_list)
    assert granularity <= n
    out_div = n // granularity
    dfs_links, dfs_nolinks = [],[]
    for i,url in enumerate(url_list) : 
        df_l, df_nl = get_table_link_data(url)
        dfs_links.append(df_l)
        dfs_nolinks.append(df_nl)
        if i % out_div == 0:
            complete_pct = round((i / n) * 100,1)
            print(f"{complete_pct}% complete")
    df_link = pd.concat(dfs_links, axis=0)
    df_nolink = pd.concat(dfs_nolinks, axis=0)
    df_link.to_parquet(os.path.join(tables_dir, 'file_links_df.parquet'))
    df_nolink.to_parquet(os.path.join(tables_dir, 'claim_nolink_adtl.parquet'))
    

    
    
#s =['http://www.arm.ariskm.com/clients/9/sinisters/131','http://www.arm.ariskm.com/clients/9/sinisters/130','http://www.arm.ariskm.com/clients/86/sinisters/338']
#assemble_tables(s,1)

# COMMAND ----------

# MAGIC %md # Save process for all files

# COMMAND ----------

if save_again: 
    #takes about 3 hours
    assemble_tables(all_urls, 75)
df_links = pd.read_parquet(os.path.join(tables_dir, 'file_links_df.parquet'))

# COMMAND ----------

df_links_mod = df_links.copy()
df_links_mod['extension'] = df_links_mod['link'].apply(lambda v : Path(v).suffix.lower())
df_links_mod['file_temp'] = df_links_mod['Nombre archivo'].str.replace('/','-') + df_links_mod['extension']
df_links_mod['counter']=1
df_links_mod['file_repeat'] = df_links_mod[['file_temp','client','claim','counter']].groupby(['client','claim','file_temp'])['counter'].cumsum() -1


choice_fnc = lambda x : x['file_temp'] if x['file_repeat'] < 1 else x['Nombre archivo'] + ' (' + str(x['file_repeat']) + ')' + x['extension']
df_links_mod['file_final'] = df_links_mod.apply(choice_fnc, axis=1)
df_links_mod['path_to_save'] = df_links_mod.apply(lambda x : os.path.join(x['save_path'],x['file_final'].replace(' ','+')), axis=1)
df_links_mod = df_links_mod.reset_index()
if save_again : 
    df_links_mod.to_parquet(os.path.join(tables_dir, 'file_links_with_full_path.parquet'))

# COMMAND ----------

# MAGIC %md # Open and save files in the desired path

# COMMAND ----------

from urllib.request import urlretrieve

def retrieve_save_files(df, granularity = 100) : 
    """
    loops through all rows of df 
    retrieves file & saves it to dbfs location
    """
    n = len(df) 
    errors = []
    assert granularity <= n
    out_div = n // granularity    
    for i, r in df.iterrows() : 
        try : 
            urlretrieve(r['link'], r['path_to_save'])
        except : 
            print(f"some error for {r['link']}. Unable to save in {r['path_to_save']}")
            errors.append((r['link'],r['path_to_save']))
        if i % out_div == 0:
            complete_pct = round((i / n) * 100,1)
            print(f"{complete_pct}% complete")

            #return a log of failures rather than print
            
if save_again : 
    retrieve_save_files(df_links_mod, granularity=100)

# COMMAND ----------

errors = [
    """some error for https://arm-bucket1.s3.amazonaws.com/uploads/sinisterdoc/nuevo-documento/2021_06_11_16_39_b3bcf886-2c07-4929-bbe7-53fa053460ab.pdf. Unable to save in /dbfs/FileStore/projects/users/pnormile/arm/client_81/siniestro_2372/Documentos Embarque.pdf""",
    """some error for https://arm-bucket1.s3.amazonaws.com/uploads/sinisterdoc/nuevo-documento/2018_06_08_21_09_c0b720db-f087-4446-9293-31b79b2d1c5a.xls. Unable to save in /dbfs/FileStore/projects/users/pnormile/arm/client_18/siniestro_77/PACKING LIST.xls""",
    """some error for https://arm-bucket1.s3.amazonaws.com/uploads/sinisterdoc/nuevo-documento/2018_12_08_17_03_4f13e424-a6e6-4390-8f84-3e7f04e6c1e4.pdf. Unable to save in /dbfs/FileStore/projects/users/pnormile/arm/client_33/siniestro_323/Claim Bill.pdf""",
    """some error for https://arm-bucket1.s3.amazonaws.com/uploads/judicialcost/nuevo-documento/2019_07_23_21_21_bc3b331b-f6de-41d5-a824-dd46b5b70920.pdf. Unable to save in /dbfs/FileStore/projects/users/pnormile/arm/client_99/siniestro_605/Tracking.pdf""",
    """some error for https://arm-bucket1.s3.amazonaws.com/uploads/sinisterdoc/nuevo-documento/2019_12_30_18_35_7b794a26-4b67-4380-a77e-d0ed04b3e05b.pdf. Unable to save in /dbfs/FileStore/projects/users/pnormile/arm/client_105/siniestro_940/3.2. Cold Treatment (1).pdf""",
    """some error for https://arm-bucket1.s3.amazonaws.com/uploads/sinisterdoc/nuevo-documento/2021_05_26_15_59_ab09c059-d7bb-463d-a066-767d9c09f969.pdf. Unable to save in /dbfs/FileStore/projects/users/pnormile/arm/client_105/siniestro_1841/Liq. F005-00005233.pdf""",
    """some error for https://arm-bucket1.s3.amazonaws.com/uploads/sinisterdoc/nuevo-documento/2021_05_20_14_37_38f5c46f-a098-45f6-81c8-e31d1e0963ac.pdf. Unable to save in /dbfs/FileStore/projects/users/pnormile/arm/client_102/siniestro_1939/Tracking.pdf"""
]

# COMMAND ----------

# MAGIC %md # Rename files with spaces
# MAGIC 
# MAGIC If you removed spaces in the name, you do not need to run this

# COMMAND ----------

run_section = False

# COMMAND ----------

def rename_file_remove_old(old, remove_char=' ',replace_char='+') : 
    """
    replace character in old file making new file & drop old file
    """
    errors = []
    try : 
        new = old.replace(remove_char,replace_char).replace('[','(').replace(']',')').replace('%20','+')
        dbutils.fs.cp(old, new)
        dbutils.fs.rm(old)
    except : 
        print(f'unable to rename {old}')
        errors.append((old),(new))

# COMMAND ----------

if run_section : 
    public_spark = public_path.replace('/dbfs','dbfs:')
    clients = [x.path for x in dbutils.fs.ls(public_spark) if x.name != 'tables/']
    print(f"{len(clients)} clients total")
    siniestros = [x.path for y in clients for x in dbutils.fs.ls(y) ]
    m = len(siniestros)
    print(f"{m} claims total")
    files = [x.path for y in siniestros for x in dbutils.fs.ls(y)]
    n = len(files) 
    print(f"{n} files total")
    for i,fl in enumerate(files) :
        if ' ' in fl : 
            rename_file_remove_old(fl, ' ', '+')
        if i % 450 == 0 : 
            print(f"{round((i / n)*100, 0)}% complete")

# COMMAND ----------

errors = [
    """unable to rename dbfs:/FileStore/projects/users/pnormile/arm/client_158/siniestro_3237/Termografos BCAH0544[2].pdf""",
    """unable to rename dbfs:/FileStore/projects/users/pnormile/arm/client_158/siniestro_3237/termografo BCAH0545[80].pdf""",
    """unable to rename dbfs:/FileStore/projects/users/pnormile/arm/client_82/siniestro_1757/Liquidación Alfaberries WE 03-06-21[90].pdf""",
    """unable to rename dbfs:/FileStore/projects/users/pnormile/arm/client_82/siniestro_1986/Liquidación Alfaberries WE 02-27-21[56].pdf"""
]

# COMMAND ----------

# MAGIC %md # Clients

# COMMAND ----------

client_pages = ['http://www.arm.ariskm.com/clients'] + [f'http://www.arm.ariskm.com/clients?page={i}' for i in range(2,5)]
#dfs_clients = [get_table_page(x) for x in client_pages]
def get_link_c(td) : 
    if type(td) == bs4.element.Tag : 
        ch = [*td.children]
        try : 
            a = [*ch[1].children][1]
            atr = a.attrs
            if 'href' in atr and len(atr) == 1 : 
                return a['href']
        except : pass

def get_table_client(page) :
    soup = get_soup(page).find('table', attrs={'class':'table table-hover'})
    ch = [*soup.children]
    thead = ch[1]
    tbody = ch[3]
    colnames = col_names_from_thead(thead)
    data = table_data_from_tbody(tbody,get_link_c)
    df = pd.DataFrame(data, columns=colnames)
    return df
dfs_clients = [get_table_client(x) for x in client_pages]
df_clients = pd.concat(dfs_clients)

# COMMAND ----------

if save_again : 
    df_clients.to_parquet(os.path.join(tables_dir, 'client_info_table.parquet'))
