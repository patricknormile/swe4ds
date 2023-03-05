# Databricks notebook source
# MAGIC %md
# MAGIC 
# MAGIC ## Overview
# MAGIC 
# MAGIC This notebook loads the historical data purchased from IHS Markit into historical tables in the `ihs_markit` schema. The monthly data that they provide periodically is ingested by Fivetran into corresponding tables that do not have a `_historical` suffix. Since Fivetran and Spark schema inference work differently (and because Fivetran normalizes column names to snake_case), any process that unions these tables needs to perform normalization.

# COMMAND ----------

def load_file(basename, delimiter=","):
    file_location = f"/FileStore/tables/ihs_markit/{basename}"
    
    df = spark.read.format("csv") \
      .option("inferSchema", "true") \
      .option("header", "true") \
      .option("sep", delimiter) \
      .load(file_location)

    return df

# COMMAND ----------

# Load AIS data
ais_2019 = load_file('CHData_2019.gz', delimiter="\t")
ais_2020 = load_file('CHData_2020.gz', delimiter="\t")
ais_2021 = load_file('CHData_2021.gz', delimiter="\t")
ais_2022 = load_file('CHData_2022.gz', delimiter="\t")
ais_all = ais_2019.union(ais_2020).union(ais_2021).union(ais_2022)

ais_all.createOrReplaceTempView('ais_historical')

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace table parsyl.ihs_markit.ais_historical as
# MAGIC   select * from ais_historical where LRIMOShipNo is not null;
# MAGIC   
# MAGIC alter parsyl.ihs_markit.ais_historical owner to `Data Engineering`;

# COMMAND ----------

port_calls_2019 = load_file('MovementData_2019.gz')
port_calls_2020 = load_file('MovementData_2020.gz')
port_calls_2021 = load_file('MovementData_2021.gz')
port_calls_2022 = load_file('MovementData_2022.gz')
port_calls_all = port_calls_2019.union(port_calls_2020).union(port_calls_2021).union(port_calls_2022)

port_calls_all.createOrReplaceTempView('port_calls_historical')

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace table parsyl.ihs_markit.port_calls_historical as
# MAGIC   select * from port_calls_historical where CallID is not null;
# MAGIC   
# MAGIC alter parsyl.ihs_markit.port_calls_historical owner to `Data Engineering`;

# COMMAND ----------

berth_calls_2019 = load_file('202302171306_BerthCalls_2019.gz')
berth_calls_2020 = load_file('202302171324_BerthCalls_2020.gz')
berth_calls_2021 = load_file('202302171344_BerthCalls_2021.gz')
berth_calls_2022 = load_file('202302171356_BerthCalls_2022.gz')
berth_calls_all = berth_calls_2019.union(berth_calls_2020).union(berth_calls_2021).union(berth_calls_2022)

berth_calls_all.createOrReplaceTempView('berth_calls_historical')

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace table parsyl.ihs_markit.berth_calls_historical as
# MAGIC   select * from berth_calls_historical where CallingID <> 'CallingID';
# MAGIC 
# MAGIC alter parsyl.ihs_markit.berth_calls_historical owner to `Data Engineering`;
