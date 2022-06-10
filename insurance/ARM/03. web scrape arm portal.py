# Databricks notebook source
# MAGIC %run "./arm_config"

# COMMAND ----------

base_page = "http://www.arm.ariskm.com/login"

user = 'bhubbard@parsyl.com'
pwd = '123456'

import requests, json
from lxml import html
import urllib
from bs4 import BeautifulSoup as bs

from pathlib import Path
import sys
import os
sys.path.append(os.path.abspath('../../shared'))

payload = {'email':user, 'password':pwd}

session_requests = requests.session()
result = session_requests.get(base_page)

tree = html.fromstring(result.text)

# COMMAND ----------

sys.path

# COMMAND ----------

from dbenv import db_name, project_dir

# COMMAND ----------

result = session_requests.post(
	base_page, 
	data = payload, 
	headers = dict(referer=base_page)
)

# COMMAND ----------

result

# COMMAND ----------

# MAGIC %md
# MAGIC # Start session

# COMMAND ----------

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

# COMMAND ----------

def get_soup(url) : 
    response = requests.get()

# COMMAND ----------

soup = bs(response.content)
print(soup.prettify())

# COMMAND ----------

soup.find_all('a')

# COMMAND ----------

# MAGIC %md
# MAGIC # Clients

# COMMAND ----------

clients_response = requests.get('http://www.arm.ariskm.com/clients', cookies=cookies, headers=headers, verify=False)
soup_c = bs(clients_response.content, 'html.parser')
print(soup_c.prettify())

# COMMAND ----------

client_table_html = soup_c.find_all('table')[0]

# COMMAND ----------

client_table_html

# COMMAND ----------

pd.read_html(str(client_table_html))[0]

# COMMAND ----------

# MAGIC %md 
# MAGIC # Historical page
# MAGIC 
# MAGIC http://www.arm.ariskm.com/historial_siniestros

# COMMAND ----------

page_historical = 'http://www.arm.ariskm.com/historial_siniestros'

# COMMAND ----------

# MAGIC %md 
# MAGIC # Main Page

# COMMAND ----------

s = requests.Session()
s.get(base_page)
s.auth = (user,pwd)

# COMMAND ----------

s.post(base_page, payload)
