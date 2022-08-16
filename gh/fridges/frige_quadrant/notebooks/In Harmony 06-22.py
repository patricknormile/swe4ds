# Databricks notebook source
import pandas as pd
import numpy as np


# COMMAND ----------

# MAGIC %run ./Gen_Report

# COMMAND ----------

ih_report = main(company_id = '34985256-ae50-11e9-aa18-83a71cd878cd',
                 cnt_types = ['refrigerator'],
                 accept_null = True,
                 start_date_time = '2022-04-01',
                 stop_date_time = '2022-07-01',
                 temp_upper_band = 8,
                 temp_lower_band = 2,
                 min_readings = 1000,
                 gen_visuals = True
                )

# COMMAND ----------

ih_report

# COMMAND ----------

ih_report[['in_spec_flag','vol_flag']].value_counts()

# COMMAND ----------

# presentation: https://docs.google.com/presentation/d/1T2CK34wT_NPN18swr8r0zqyypMz70V7PxUZgtdAWF9s/edit#slide=id.g118eca8cc5e_0_24
# sheet: https://docs.google.com/spreadsheets/d/1AeIu20BcCVvlocIGpWnh0kpG461f_NXRbdqQZqojMmI/edit#gid=260613960
