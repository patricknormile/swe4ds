# Databricks notebook source
# MAGIC %md
# MAGIC # One-time fix
# MAGIC
# MAGIC This is a one-time fix to add a date column since in previous versions I accidentally added the time.ctime() string as the update time. This makes previous versions have a datetime timestamp in addition to the string. Future versions should have this same fix.

# COMMAND ----------

# MAGIC %run "./usda_data_config"

# COMMAND ----------

dbutils.widgets.dropdown("do again","n",["n","y"])

# COMMAND ----------

from datetime import datetime
from pyspark.sql.functions import udf
from pyspark.sql.types import TimestampType

usda_bronze_path = 'parsyl.prod_bronze.usda_commodity_volume_report'

def make_time(x) :
    return datetime.strptime(x, "%a %b %d %H:%M:%S %Y")
udf_make_time = udf(make_time, TimestampType())
doagain = dbutils.widgets.get("do again") == "y"
if doagain:
    (sql('select * from parsyl.prod_bronze.usda_commodity_volume_report')
     .withColumn('__ingested_at', udf_make_time('time'))
     .write
     .mode('overwrite')
     .format('delta')
     .saveAsTable(usda_bronze_path)
    )
