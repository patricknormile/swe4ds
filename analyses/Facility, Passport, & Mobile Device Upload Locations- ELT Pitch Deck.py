# Databricks notebook source
#Installed on Cluster: databricks-mosaic ; geopy

# COMMAND ----------

# MAGIC %md Standard Libraries

# COMMAND ----------

import pandas as pd
import numpy as np

# COMMAND ----------

# MAGIC %md PySpark Dependencies

# COMMAND ----------

from pyspark.databricks.sql.functions import *

from pyspark.sql import functions as F

from pyspark.sql.types import *

from pyspark.sql.functions import *
import mosaic as mos

from mosaic import enable_mosaic
enable_mosaic(spark, dbutils)

# COMMAND ----------

# MAGIC %md **Facility Location Data (All Source Types, All Lines-of-Business)**

# COMMAND ----------

esri = """

with esri_facility_mapping as 

(
	select 
	
		loc.id
		,loc.source
        ,'esri' as esri_source
		,loc.address_id
        ,case when loc.latitude IS NOT NULL AND loc.longitude IS NOT NULL
                 		 AND cast(loc.latitude as float) between -90 and 90 
                 	   AND cast(loc.longitude as float) between -180 and 180
                     THEN 'Yes'
                     ELSE 'No' END as valid_coordinates
		,loc.longitude
		,loc.latitude
		,addr.street_address
		,addr.locality
		,addr.region
		,addr.country
		,place.type
		,company.name as company_name
		,company.market as market
		
	from 
    
		prod_silver.location loc
		
		LEFT JOIN prod_silver.address addr on loc.address_id = addr.id
	  --- address.id IS PK ; location.address_id (FK)
	
		LEFT JOIN prod_silver.place place on loc.id = place.location_id 
		--- place.location_id is FK to location.id (PK)
		
		LEFT JOIN prod_silver.company company on place.company_id = company.id
		--- place.company_id is FK to company.id

)
	
select

	esri.*
	
from esri_facility_mapping esri 

where esri.valid_coordinates = 'Yes'

"""

# COMMAND ----------

#Create Spark SQL DF

    #https://spark.apache.org/docs/latest/sql-getting-started.html

    #https://spark.apache.org/docs/latest/api/python/reference/pyspark.sql/api/pyspark.sql.DataFrame.toPandas.html

location_df = spark.sql(esri)

# COMMAND ----------

# MAGIC %md **H3 Encoding of Lat/Long Coordinates**
# MAGIC 
# MAGIC Resources:
# MAGIC   *  https://docs.databricks.com/sql/language-manual/sql-ref-h3-geospatial-functions-quickstart.html
# MAGIC   *  https://docs.databricks.com/sql/language-manual/functions/h3_longlatash3.html
# MAGIC   *  https://towardsdatascience.com/4-different-ways-of-creating-a-new-column-with-pyspark-1a6782fe764e -> 4.)
# MAGIC   * https://spark.apache.org/docs/3.1.1/api/python/reference/api/pyspark.sql.DataFrame.select.html
# MAGIC   * https://spark.apache.org/docs/3.1.3/api/python/reference/api/pyspark.sql.functions.lit.html
# MAGIC   * https://spark.apache.org/docs/3.1.2/api/python/reference/api/pyspark.sql.Column.alias.html

# COMMAND ----------

# Explanation of average hexagon sizes @ varying resolutions (0-15 range): 
    # https://h3geo.org/docs/core-library/restable/#average-area-in-m2
    
facility_location_df = location_df.select('*',F.lit(mos.grid_longlatascellid('longitude','latitude', lit(7))).alias('h3_id_esri'))

#Below functions from Databricks H3 did not render reliably in Kepler.GL, so used Mosaic functions (also by Databricks, see GIS resources below)
#h3_longlatash3string
#h3_longlatash3

display(facility_location_df)

# COMMAND ----------

# MAGIC %md **Passport Device Shadow Data (Includes "ingested_at" Filter, Removes "Test" Devices per Marika)**
# MAGIC 
# MAGIC *https://docs.google.com/spreadsheets/d/1ij3niuFHU0tjKx_8n-7FxhvGFOR2dCMgjnc-1CyNW7I/edit#gid=780857490

# COMMAND ----------

shadow = """

with joined_shadow as 

(

with device_shadow as 

(
	select 
		case when shadow.location_latitude IS NOT NULL AND shadow.location_longitude IS NOT NULL
                 		 AND cast(shadow.location_latitude as float) between -90 and 90 
                 	   AND cast(shadow.location_longitude as float) between -180 and 180
                     THEN 'Yes'
                     ELSE 'No' END as shadow_valid_coordinates
        ,'device_shadow' as shadow_source            
		,shadow.location_latitude
		,shadow.location_longitude
		,shadow.device_id
		,device.label
		,device.company_id
		,device.place_id
		,device.model
		,company.name
		,company.market
    ,place.id
    ,place.location_id
  
        
	from prod_silver.device_shadow shadow
	
		LEFT JOIN prod_silver.device device on shadow.device_id = device.id
        --- shadow.device_id is (FK) to device.id (PK) (confirmed by Andrew 1/12/23)
        
        LEFT JOIN prod_silver.company company on device.company_id = company.id
		---device.company_id is FK to company.id (PK)

		LEFT JOIN prod_silver.place place on device.place_id = place.id
		--- device.place_id is FK to place.id (PK)
        
    where shadow.ingested_at = '2023-01-11 00:00:00'
    and shadow.device_id NOT IN (
    
    '1f0a5f99',
     '1f0a962e',
     '1f0d660c',
     '1f0e3c80',
     '7b000095',
     '7b042075',
     '1f0e9e89',
     '1f0b1463',
     '1f0b5ff9',
     '1f0d30c4',
     '1f0d1a20',
     '1f0b6080',
     '1f081e87',
     '1f09c2f2',
     '7b02c4c2',
     '7b02829f',
     '7b02c917',
     '7b044c63',
     '7b000ca9',
     '1f0d619a',
     '1f0ac07e',
     '1f0d4a8e',
     '1f0d7451',
     '1f0e046f',
     '1f0f3c01',
     '1f0b5aaa',
     '1f090f2a',
     '1f0b1e3e',
     '1f09c5e0',
     '7b05f355',
     '7b00908f',
     '1f093c58',
     '1f0ac320',
     '1f0811f3',
     '7b07c4ef',
     '1f0b2505',
     '1f0d4a8e',
     '1f0f126e',
     '1f09f702',
     '1f0e8280',
     '7b04a547'
    
    )

)

select

   *
from device_shadow

where
    device_shadow.shadow_valid_coordinates = 'Yes'
    
)

select 

shadow_valid_coordinates
,shadow_source
,location_latitude as passport_latitude_shadow
,location_longitude as passport_longitude_shadow
,name as company_name_shadow
,market as market_shadow
,location_id
,device_id as associated_passport_device_id

from joined_shadow

"""

# COMMAND ----------

#Create Spark SQL DF

shadow_df = spark.sql(shadow)

# COMMAND ----------

# MAGIC %md **H3 Encoding of Lat/Long Coordinates**

# COMMAND ----------

# Explanation of average hexagon sizes @ varying resolutions (0-15 range): 
    # https://h3geo.org/docs/core-library/restable/#average-area-in-m2
    
passport_shadow_df = shadow_df.select('*',F.lit(mos.grid_longlatascellid('passport_longitude_shadow','passport_latitude_shadow', lit(7))).alias('h3_id_shadow'))

display(passport_shadow_df)

# COMMAND ----------

# MAGIC %md **Create Temp Views for SQL-Language Joins**
# MAGIC 
# MAGIC     * https://spark.apache.org/docs/3.1.3/api/python/reference/api/pyspark.sql.DataFrame.createOrReplaceTempView.html
# MAGIC     
# MAGIC     * https://docs.databricks.com/notebooks/notebooks-code.html**

# COMMAND ----------

facility_location_df.createOrReplaceTempView('facility_location_view')

passport_shadow_df.createOrReplaceTempView('passport_shadow_view')

# COMMAND ----------

#Validate Unique H3 Counts for H3 UNION DISTINCT (@ resolution = '3')

# COMMAND ----------

# MAGIC %sql
# MAGIC 
# MAGIC select count(distinct a.h3_id) from
# MAGIC 
# MAGIC (
# MAGIC (select h3_id_esri as h3_id from facility_location_view) UNION ALL (select h3_id_shadow as h3_id from passport_shadow_view)
# MAGIC )a

# COMMAND ----------

# MAGIC %md **For Mapping & Analyzing Unique H3 Ids in Kepler, We Need to:**
# MAGIC 
# MAGIC    **UNION DISTINCT the H3 ids; no Other Dimensions for Now**

# COMMAND ----------

# MAGIC %sql
# MAGIC 
# MAGIC (select h3_id_esri as h3_id from facility_location_view) UNION DISTINCT (select h3_id_shadow as h3_id from passport_shadow_view)

# COMMAND ----------

#Persist as PySpark DF

h3_only_master_df = _sqldf

# COMMAND ----------

# MAGIC %md **GIS Tool: Databricks Mosaic Kepler**
# MAGIC 
# MAGIC *Notes:
# MAGIC   * Set color to Parsyl Blue: #29ACF0
# MAGIC     * -> This doesn't appear to cache across sessions; need to manually re-assign for new renderings
# MAGIC   * The input (apparently) needs to be a PySpark DF (or SQL Table/View) instead of a Pandas DF
# MAGIC   * The input parameters must be in double quotes ("") and not single quotes ('')
# MAGIC 
# MAGIC *References:
# MAGIC * https://databrickslabs.github.io/mosaic/usage/kepler.html
# MAGIC 
# MAGIC * https://www.databricks.com/blog/2022/05/02/high-scale-geospatial-processing-with-mosaic.html

# COMMAND ----------

# MAGIC %%mosaic_kepler
# MAGIC h3_only_master_df "h3_id" "h3" 10000

# COMMAND ----------

# MAGIC %md **Misc Notes**

# COMMAND ----------

'''
#Method Links:
    #* https://www.dataquest.io/blog/tutorial-add-column-pandas-dataframe-based-on-if-else-condition/
    #* https://numpy.org/doc/stable/reference/generated/numpy.select.html
    #* https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.notna.html
    #* https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html#pandas.DataFrame.isna

#Using the 'valid_coordinates' fields for the "data_source" logic, as at least one is guaranteed to be present for every record in the full_outer_df (whereas id/location_id is not)

conditions = [   
    (full_outer_df['valid_coordinates'].notna()) & (full_outer_df['shadow_valid_coordinates'].notna()),
    (full_outer_df['valid_coordinates'].notna()) & (full_outer_df['shadow_valid_coordinates'].isna()),
    (full_outer_df['valid_coordinates'].isna()) & (full_outer_df['shadow_valid_coordinates'].notna()) 
]

values = ['esri_and_shadow','esri','shadow']

full_outer_df['data_source'] = np.select(conditions, values)

display(full_outer_df)
'''

# COMMAND ----------

# MAGIC %md **Facility & Passport Location View**
# MAGIC * Trim down the Columns for Neatness

# COMMAND ----------

'''
location_report_df = full_outer_df.filter(items = ['company_name', 'market', 'id', 'street_address', 'locality', 'region', 'country', 'latitude', 'longitude', 'data_source','associated_passport_device_id', 'passport_latitude_shadow', 'passport_longitude_shadow', 'company_name_shadow', 'market_shadow','location_id', 'h3_id_esri','h3_id_shadow'], axis = 'columns')

display(location_report_df)

#Footnote:
  #location_id = 'f3fb55ea-2dd6-11ed-a020-936c82190351'; there are 2 unique devices in device_shadow which map to the same location_id. (esri+esri_and_shadow) > (esri) because there will be an additional row for this when joined to shadow. The second row is already in shadow, which is why (shadow+esri_and_shadow) = (shadow) 
# Testing the data & logic for accuracy/completeness:
#* ESRI query: OK
#* Shadow totals: OK per Elliot
#* Outer join totals logic: OK
'''

# COMMAND ----------

# MAGIC %md **Notes:**
# MAGIC 
# MAGIC **How many locations to we expect a signal from vs. what do we have a signal for (by Country/Company)**
# MAGIC 
# MAGIC **Per Elliot: All Passports (in Shadow Data) should have a corresponding Facility/Location. There will be handful of exceptions @ given time, but generally should hold true. However, this is not always a link that's established in the data** 
# MAGIC * Many Locations won't have a Passport at all. 
