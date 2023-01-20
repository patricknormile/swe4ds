# Databricks notebook source
# MAGIC %md # Find inconsistencies in model names

# COMMAND ----------

# MAGIC %sql
# MAGIC select
# MAGIC   *
# MAGIC from
# MAGIC   parsyl.prod_silver.carrier_shipments
# MAGIC where
# MAGIC   model in ('X4 7500 ADE')

# COMMAND ----------

# MAGIC %sql
# MAGIC select distinct model from   parsyl.prod_silver.carrier_shipments

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from
# MAGIC (
# MAGIC select
# MAGIC   a.ReadID, A.AssetName, A.AssetID, A.CompanyID, A.EventType, A.EventDateTimeUTC,
# MAGIC   a.TRUSerialNumber, a.TRUModelNumber, a.DeviceID, a.DeviceFirmwareVersion,
# MAGIC   a.TruControlSystemType, a.PowerStatus, a.PowerSource, a.ControlMode,
# MAGIC   a.Comp1OperatingMode, a.Comp2OperatingMode, a.Comp3OperatingMode, a.DoorOpen,
# MAGIC   a.RemoteSwitch1Open, a.RemoteSwitch2Open, a.SwitchOnHours, a.EngineRunHours,
# MAGIC   a.StandbyHours, a.DeviceBatteryVoltage, a.EngineSpeed, a.AmbientTemp, a.SetpointTemp1,
# MAGIC   a.SetpointTemp2, a.SetpointTemp3, a.ReturnAirTemp1, a.ReturnAirTemp2, a.ReturnAirTemp3,
# MAGIC   a.SupplyAirTemp1, a.SupplyAirTemp2, a.SupplyAirTemp3, a.AlarmCodes, a.AlarmShutdown,
# MAGIC   a.FuelLevel, a.ActiveIntellisetName, a.CommunicationMode, a.TruSoftwareVersion,
# MAGIC   a.BatteryVoltage, a.PowerControlMode, a.Latitude, a.Longitude,
# MAGIC   b.model,
# MAGIC   row_number() over(partition by a.seg_id order by a.EventDateTimeUTC) as rn
# MAGIC from
# MAGIC   parsyl.prod_bronze.carrier_raw_ts a
# MAGIC   inner join parsyl.prod_bronze.carrier_model_info b on a.TRUModelNumber = b.index
# MAGIC where
# MAGIC   a.seg_id in ('205321S_sh_11','18101_sh_29','1948105HR_sh_0','18099_sh_4')
# MAGIC )
# MAGIC where rn <= 20

# COMMAND ----------

import pandas as pd
import numpy as np
import os
import geopandas as gpd
from collections import defaultdict
import pickle
from shapely.geometry import Point
from pyspark.sql import SQLContext
from itertools import product
from functools import reduce
from pyspark.sql import DataFrame
from pyspark.sql.types import IntegerType, StringType, DoubleType, StructType, ArrayType, StructField, BooleanType
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
sns.set()

from pathlib import Path
import sys
import os
import re
sys.path.append(os.path.abspath('../../../../shared'))
from dbenv import db_name, project_dir, public_dir, public_url

carrier_dir = public_dir('carrier')
carrier_dir_spark = carrier_dir.replace('/dbfs','dbfs:')
if not os.path.exists(carrier_dir) :
    Path(carrier_dir).mkdir()

# COMMAND ----------

# MAGIC %md # Note
# MAGIC
# MAGIC this won't work running a second time unless you change the version on carrier_model_info to earlier version

# COMMAND ----------

model_path = 'Parsyl_Model_Number_Conversion_Table.csv'
carrier_path, carrier_spath = lambda x : os.path.join(carrier_dir, x), lambda x : os.path.join(carrier_dir_spark,x)
old_model_table = sqlContext.sql('select * from parsyl.prod_bronze.carrier_model_info')
new_model_table = spark.read.format('csv').option('header','true').load(carrier_spath(model_path))

# COMMAND ----------

old_model_table.display(), new_model_table.display()

# COMMAND ----------

old_model_table.join(new_model_table,old_model_table['index']==new_model_table['TRUModelNumber'],'left').display()

# COMMAND ----------

# MAGIC %md #Put new table in bronze
# MAGIC
# MAGIC New table is what you should be using going forward for model name
# MAGIC
# MAGIC Overwrite previous delta table & use this

# COMMAND ----------

save_model_path = 'parsyl.prod_bronze.carrier_model_info'

model_df_spark = new_model_table.withColumnRenamed('TRUModelNumber','index')

model_df_spark.write.format("delta").mode('overwrite').saveAsTable(save_model_path)
