# Databricks notebook source
# MAGIC %run "../usda_data_config"

# COMMAND ----------

# MAGIC %run "../usda_data_commodity_report_functions"

# COMMAND ----------

from dbenv import db_name # use this
from datetime import datetime
usda_bronze_path = 'prod_bronze.usda_commodity_volume_report'
site='https://www.ams.usda.gov/market-news/fruit-and-vegetable-weekly-us-commodity-shipment-reports-commodity'
site_content = requests.get(site).content
soup = bs(site_content)
table_links = soup.find_all('td')
links_names = [(y.get('href'),[*y.children][0]) for x in table_links for y in x.find_all('a')]
track={}
for l,n in links_names : 
    url = urljoin(site,l)
    track[n] = requests.get(url).content
now = time.ctime()
now_time = datetime.strptime(now, "%a %b %d %H:%M:%S %Y")
data_collected = []
for k,v in track.items() : 
    try : 
        data_ = parse_text_data(v)
    except : 
        raise ValueError(k)
    data_['link_name'] = k
    data_['time'] = now
    data_['__ingested_at'] = now_time
    data_collected.append(data_)
df = pd.concat(data_collected,axis=0)
clean_df = df_cleanup(df)
spark_df = spark.createDataFrame(clean_df)
(spark_df
 .write
 .mode('append')
 .format('delta')
 .saveAsTable(usda_bronze_path)
)    
