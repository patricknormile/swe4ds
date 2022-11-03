# Databricks notebook source
# MAGIC %md 
# MAGIC # USDA Data
# MAGIC ## Commodity shipment reports
# MAGIC 
# MAGIC https://www.ams.usda.gov/market-news/fruit-and-vegetable-weekly-us-commodity-shipment-reports-commodity

# COMMAND ----------

# MAGIC %run "./usda_data_config"

# COMMAND ----------

# MAGIC %run "./usda_data_commodity_report_functions"

# COMMAND ----------

dbutils.widgets.dropdown("redo","no",["no","yes"])
redo = dbutils.widgets.get("redo")=="yes"
if redo : 
    site='https://www.ams.usda.gov/market-news/fruit-and-vegetable-weekly-us-commodity-shipment-reports-commodity'
    site_content = requests.get(site).content
    soup = bs(site_content)
    table_links = soup.find_all('td')
    links_names = [(y.get('href'),[*y.children][0]) for x in table_links for y in x.find_all('a')]
    track={}
    for l,n in links_names : 
        url = urljoin(site,l)
        track[n] = requests.get(url).content
     # grab document date as well
    now = time.ctime()
    data_collected = []
    for k,v in track.items() : 
        try : 
            data_ = parse_text_data(v)
        except : 
            raise ValueError(k)
        data_['link_name'] = k
        data_['time'] = now
        data_collected.append(data_)
    df = pd.concat(data_collected,axis=0)

    df.to_parquet(os.path.join(usda_table_path,'commodity_report_table_oct12'))
