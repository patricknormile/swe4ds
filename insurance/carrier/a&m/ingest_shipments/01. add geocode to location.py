# Databricks notebook source
# MAGIC %run "./ingest_config"

# COMMAND ----------

spark_shipment = sqlContext.sql('select * from parsyl.prod_bronze.carrier_agged_shipments')

# COMMAND ----------

spark_shipment.display()

# COMMAND ----------

spark_shipment.count()

# COMMAND ----------

sample = spark_shipment.sample(withReplacement=False, fraction=0.001, seed=0)

# COMMAND ----------

import requests, time
def geo_lookup(server, lat, long, *args) :
    '''
    use server to reverse geocode lat long
    server - nominatim.openstreetmap.org or 34.224.102.253
    '''
    assert server in ['nominatim.openstreetmap.org', '34.224.102.253']
    query_uri = f"https://{server}/reverse?lat={lat}&lon={long}&format=geojson"
    data = requests.get(query_uri).json()['features'][0]['properties']['address']
    if server == 'nominatim.openstreetmap.org' :
        time.sleep(0.95)
    return data

geo_lookup('nominatim.openstreetmap.org', 32.80097, -97.43888)

# COMMAND ----------

from pyspark.sql.types import MapType
geo_lookup_udf = udf(lambda x,y : geo_lookup('nominatim.openstreetmap.org', x, y), MapType(StringType(),StringType()))
sample.withColumn('address_data', geo_lookup_udf( sample['first_Latitude'], sample['first_Longitude'])).display()

# COMMAND ----------

#geo_lookup('34.224.102.253',39.76088646459366, -104.98240524599767)

# COMMAND ----------

geo_lookup('nominatim.openstreetmap.org',39.760960, -104.982342)

# COMMAND ----------

# MAGIC %md # Add address (from raw gps location)

# COMMAND ----------

sh, st = spark_shipment.filter(col('seg_type') == 'sh'), spark_shipment.filter(col('seg_type') == 'st')
sh = (sh
      .withColumn('start_address', geo_lookup_udf( st['first_Latitude'], st['first_Longitude']))
      .withColumn('end_address', geo_lookup_udf(st['last_Latitude'], st['last_Longitude']))
     )
st = (st
      .withColumn('address', geo_lookup_udf( sh['first_Latitude'], sh['first_Longitude']))
     )

st_perm_table = 'parsyl.prod_bronze.carrier_agged_storage_with_location'
sh_perm_table = 'parsyl.prod_bronze.carrier_agged_shipment_with_location'
st.write.format("delta").mode('overwrite').saveAsTable(st_perm_table)
sh.write.format("delta").mode('overwrite').saveAsTable(sh_perm_table)
