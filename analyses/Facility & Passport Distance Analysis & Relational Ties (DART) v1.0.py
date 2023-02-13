# Databricks notebook source
#Installed on Cluster: databricks-mosaic ; geopy

# COMMAND ----------

# MAGIC %md Standard Libraries

# COMMAND ----------

import pandas as pd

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

# MAGIC %md **Facility Location Data (ESRI Web App entries only; all lines-of-business)**
# MAGIC 
# MAGIC **This logic filters for (Location & Lat/Long) relationships that are unique (i.e., we want to work with Lat/Long coordinates that map to only 1 Facility). Based on the data we have currently, this step is not necessary for Device Shadow data. It is a large issue with Lat/Long coordinates existing in the Location table.**

# COMMAND ----------

# MAGIC %sql
# MAGIC 
# MAGIC with esri_facility_mapping as 
# MAGIC 
# MAGIC (
# MAGIC 	select 
# MAGIC 		loc.id
# MAGIC 		,loc.source
# MAGIC 		,loc.address_id
# MAGIC 		,loc.longitude
# MAGIC 		,loc.latitude
# MAGIC 		,concat(loc.latitude,', ',loc.longitude) as coordinate_pair
# MAGIC 		,addr.street_address
# MAGIC 		,addr.locality
# MAGIC 		,addr.region
# MAGIC 		,addr.country
# MAGIC 		,place.type
# MAGIC 		,company.name as company_name
# MAGIC 		,company.market as market
# MAGIC 		
# MAGIC 	from 
# MAGIC 		parsyl.prod_silver.location loc
# MAGIC 		
# MAGIC 		LEFT JOIN parsyl.prod_silver.address addr on loc.address_id = addr.id
# MAGIC 	  --- address.id IS PK ; location.address_id (FK)
# MAGIC 	
# MAGIC 		LEFT JOIN parsyl.prod_silver.place place on loc.id = place.location_id 
# MAGIC 		--- place.location_id is FK to location.id (PK)
# MAGIC 		
# MAGIC 		LEFT JOIN parsyl.prod_silver.company company on place.company_id = company.id
# MAGIC 		--- place.company_id is FK to company.id
# MAGIC 
# MAGIC 	where 
# MAGIC         loc.source IN ('esri','esri-coordinates')
# MAGIC         --- esri filters applied per Marika
# MAGIC     
# MAGIC            and (loc.latitude between -90 and 90)
# MAGIC            and (loc.longitude between -180 and 180)
# MAGIC ),
# MAGIC 
# MAGIC 
# MAGIC unique_coordinates as
# MAGIC 
# MAGIC (
# MAGIC   select
# MAGIC 
# MAGIC    coordinate_pair
# MAGIC 
# MAGIC   from
# MAGIC   
# MAGIC     esri_facility_mapping
# MAGIC 
# MAGIC   group by
# MAGIC 
# MAGIC     coordinate_pair
# MAGIC   
# MAGIC   having count(*) = 1
# MAGIC )
# MAGIC 
# MAGIC   select
# MAGIC   
# MAGIC     esri_facility_mapping.*
# MAGIC 
# MAGIC   from
# MAGIC   
# MAGIC     esri_facility_mapping 
# MAGIC   
# MAGIC   where 
# MAGIC     exists (
# MAGIC       select coordinate_pair
# MAGIC       from unique_coordinates as unique 
# MAGIC       where esri_facility_mapping.coordinate_pair = unique.coordinate_pair
# MAGIC       )

# COMMAND ----------

location_df = _sqldf

# COMMAND ----------

# MAGIC %md **H3 encoding of Lat/Long coordinates; Including 3 resolutions of Low/Mid/High granularity for both Facility Location & Passport Shadow**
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
    
location_df = location_df.select('*',F.lit(mos.grid_longlatascellid('longitude','latitude', lit(3))).alias('h3_id_facility_3'))

# COMMAND ----------

location_df = location_df.select('*',F.lit(mos.grid_longlatascellid('longitude','latitude', lit(10))).alias('h3_id_facility_10'))

# COMMAND ----------

location_df = location_df.select('*',F.lit(mos.grid_longlatascellid('longitude','latitude', lit(15))).alias('h3_id_facility_15'))

# COMMAND ----------

# MAGIC %md **Passport Device Shadow Data (Manually removes "Test" devices per Marika; Google Sheet containing the list is linked below)**
# MAGIC 
# MAGIC   * https://docs.google.com/spreadsheets/d/1ij3niuFHU0tjKx_8n-7FxhvGFOR2dCMgjnc-1CyNW7I/edit#gid=780857490

# COMMAND ----------

# MAGIC %sql
# MAGIC 
# MAGIC with device_shadow as 
# MAGIC 
# MAGIC (
# MAGIC 	select 
# MAGIC         'device_shadow' as shadow_source            
# MAGIC 		,shadow.location_latitude
# MAGIC 		,shadow.location_longitude
# MAGIC 		,shadow.device_id
# MAGIC 		,device.label
# MAGIC 		,device.company_id
# MAGIC 		,device.place_id
# MAGIC 		,device.model
# MAGIC 		,company.name
# MAGIC 		,company.market
# MAGIC         ,place.id
# MAGIC         ,place.location_id
# MAGIC   
# MAGIC 	from parsyl.prod_silver.device_shadow_latest shadow
# MAGIC 	
# MAGIC 		LEFT JOIN parsyl.prod_silver.device device on shadow.device_id = device.id
# MAGIC         --- shadow.device_id is (FK) to device.id (PK) (confirmed by Andrew 1/12/23)
# MAGIC         
# MAGIC         LEFT JOIN parsyl.prod_silver.company company on device.company_id = company.id
# MAGIC 		---device.company_id is FK to company.id (PK)
# MAGIC 
# MAGIC 		LEFT JOIN parsyl.prod_silver.place place on device.place_id = place.id
# MAGIC 		--- device.place_id is FK to place.id (PK)
# MAGIC         
# MAGIC     where 
# MAGIC     
# MAGIC     shadow.device_id NOT IN (
# MAGIC     
# MAGIC      '1f0a5f99',
# MAGIC      '1f0a962e',
# MAGIC      '1f0d660c',
# MAGIC      '1f0e3c80',
# MAGIC      '7b000095',
# MAGIC      '7b042075',
# MAGIC      '1f0e9e89',
# MAGIC      '1f0b1463',
# MAGIC      '1f0b5ff9',
# MAGIC      '1f0d30c4',
# MAGIC      '1f0d1a20',
# MAGIC      '1f0b6080',
# MAGIC      '1f081e87',
# MAGIC      '1f09c2f2',
# MAGIC      '7b02c4c2',
# MAGIC      '7b02829f',
# MAGIC      '7b02c917',
# MAGIC      '7b044c63',
# MAGIC      '7b000ca9',
# MAGIC      '1f0d619a',
# MAGIC      '1f0ac07e',
# MAGIC      '1f0d4a8e',
# MAGIC      '1f0d7451',
# MAGIC      '1f0e046f',
# MAGIC      '1f0f3c01',
# MAGIC      '1f0b5aaa',
# MAGIC      '1f090f2a',
# MAGIC      '1f0b1e3e',
# MAGIC      '1f09c5e0',
# MAGIC      '7b05f355',
# MAGIC      '7b00908f',
# MAGIC      '1f093c58',
# MAGIC      '1f0ac320',
# MAGIC      '1f0811f3',
# MAGIC      '7b07c4ef',
# MAGIC      '1f0b2505',
# MAGIC      '1f0d4a8e',
# MAGIC      '1f0f126e',
# MAGIC      '1f09f702',
# MAGIC      '1f0e8280',
# MAGIC      '7b04a547'
# MAGIC     )
# MAGIC     
# MAGIC     and (shadow.location_latitude between -90 and 90)
# MAGIC     and (shadow.location_longitude between -180 and 180)        
# MAGIC )
# MAGIC 
# MAGIC select 
# MAGIC   shadow_source
# MAGIC   ,location_latitude as passport_latitude_shadow
# MAGIC   ,location_longitude as passport_longitude_shadow
# MAGIC   ,name as company_name_shadow
# MAGIC   ,market as market_shadow
# MAGIC   ,location_id
# MAGIC   ,device_id as associated_passport_device_id
# MAGIC 
# MAGIC from
# MAGIC     device_shadow
# MAGIC   

# COMMAND ----------

shadow_df = _sqldf

# COMMAND ----------

# MAGIC %md **H3 Encoding of Lat/Long Coordinates**

# COMMAND ----------

# Explanation of average hexagon sizes @ varying resolutions (0-15 range): 
    # https://h3geo.org/docs/core-library/restable/#average-area-in-m2
    
shadow_df = shadow_df.select('*',F.lit(mos.grid_longlatascellid('passport_longitude_shadow','passport_latitude_shadow', lit(3))).alias('h3_id_shadow_3'))

# COMMAND ----------

shadow_df = shadow_df.select('*',F.lit(mos.grid_longlatascellid('passport_longitude_shadow','passport_latitude_shadow', lit(10))).alias('h3_id_shadow_10'))

# COMMAND ----------

shadow_df = shadow_df.select('*',F.lit(mos.grid_longlatascellid('passport_longitude_shadow','passport_latitude_shadow', lit(15))).alias('h3_id_shadow_15'))

# COMMAND ----------

# MAGIC %md **Fuzzy Match of Facility Location & Passport Device Shadow Coordinates**

# COMMAND ----------

# MAGIC %md *Create Temp Views for SQL-Language Joins
# MAGIC 
# MAGIC     * https://spark.apache.org/docs/3.1.3/api/python/reference/api/pyspark.sql.DataFrame.createOrReplaceTempView.html
# MAGIC     
# MAGIC     * https://docs.databricks.com/notebooks/notebooks-code.html**

# COMMAND ----------

location_df.createOrReplaceTempView('facility_location_view')

shadow_df.createOrReplaceTempView('passport_shadow_view')

# COMMAND ----------

# MAGIC %md **Create Cartesian Product of Facility Location & Passport Device Shadow data to enable calculating all possible distance combinations between points**

# COMMAND ----------

# MAGIC %sql 
# MAGIC select * 
# MAGIC   from facility_location_view CROSS JOIN passport_shadow_view

# COMMAND ----------

cartesian_product_df = _sqldf

# COMMAND ----------

# MAGIC %md **Convert Cartesian Product to Pandas DF (Required for Geopy distance calculation & for creating Lat/Long tuples in the correct format)**

# COMMAND ----------

cartesian_df = cartesian_product_df.toPandas()

# COMMAND ----------

# MAGIC  %md
# MAGIC     * Creating a column of Lat/Long tuples in a format that Geopy accepts
# MAGIC 
# MAGIC * https://towardsdatascience.com/everything-you-should-know-about-python-zip-function-fba0e4e13361
# MAGIC * https://www.statology.org/pandas-create-tuple-from-two-columns/
# MAGIC * https://pandas.pydata.org/docs/getting_started/intro_tutorials/05_add_columns.html
# MAGIC * https://www.w3schools.com/python/ref_func_list.asp
# MAGIC * https://www.w3schools.com/python/ref_func_zip.asp#:~:text=The%20zip()%20function%20returns,iterator%20are%20paired%20together%20etc.

# COMMAND ----------

cartesian_df['facility_coordinates'] = list(zip(cartesian_df['latitude'], cartesian_df['longitude']))

cartesian_df['passport_coordinates'] = list(zip(cartesian_df['passport_latitude_shadow'], cartesian_df['passport_longitude_shadow']))

# COMMAND ----------

# MAGIC %md **Calculate All Possible Distance Mappings Between Facilities & Passports**
# MAGIC 
# MAGIC * Resources:
# MAGIC 
# MAGIC * https://geopy.readthedocs.io/en/stable/#module-geopy.distance
# MAGIC 
# MAGIC * https://community.esri.com/t5/coordinate-reference-systems-blog/geodesic-distances-how-long-is-that-line-again/ba-p/902188
# MAGIC 
# MAGIC * https://stackoverflow.com/questions/50402199/error-while-getting-the-distance-between-two-co-ordinates
# MAGIC 
# MAGIC * https://sparkbyexamples.com/pandas/pandas-apply-function-to-every-row/
# MAGIC 
# MAGIC * https://sparkbyexamples.com/pandas/pandas-apply-function-usage-examples/

# COMMAND ----------

#Distance UDF using Geopy

from geopy import distance

def distance_calculator (cartesian_df):
    point_a = cartesian_df['facility_coordinates']
    point_b = cartesian_df['passport_coordinates']
    return distance.distance(point_a, point_b).miles

cartesian_df['distance_in_miles'] = cartesian_df.apply(distance_calculator, axis =1)

# COMMAND ----------

# MAGIC %md Convert to SQL temp table for ease of filtering matches

# COMMAND ----------

cartesian_spark_df = spark.createDataFrame(cartesian_df)

cartesian_spark_df.createOrReplaceTempView('cartesian_view')

# COMMAND ----------

# MAGIC %md **Analyze the Cartesian Product for Matches that occur based on:**
# MAGIC * 1.) Location_ID
# MAGIC * 2.) Geodesic Distance <= 1 mile 
# MAGIC   * This is an acceptable business rule per Sydney:
# MAGIC     * "...as long as the facility location is correct, I would bet a threshold of a mile should match with basically any quality Passport GNSS location we’ve seen."

# COMMAND ----------

# MAGIC %sql 
# MAGIC 
# MAGIC with all_matches as (
# MAGIC 
# MAGIC select 
# MAGIC   *
# MAGIC   ,CASE WHEN id = location_id THEN 'Location ID Match'
# MAGIC     --- location.id is PK ; place.location_id is FK
# MAGIC     
# MAGIC         WHEN distance_in_miles <= 1 THEN 'Distance Match'
# MAGIC         ELSE 'No Match' END as Match_Results
# MAGIC   
# MAGIC from cartesian_view
# MAGIC 
# MAGIC )
# MAGIC 
# MAGIC select *
# MAGIC 
# MAGIC from all_matches where Match_Results <> 'No Match'

# COMMAND ----------

match_results_df = _sqldf

match_results_df.createOrReplaceTempView('match_results_view')

# COMMAND ----------

# MAGIC %md **Final View**
# MAGIC   * Matches are further cleaned in this step to ensure that, in the event of a Distance Match (when Location_ID match is not possible):
# MAGIC     * Passport Shadow coordinates are only matched to the closest Facility Location (otherwise, a Passport Shadow could match with multiple Facility Locations)
# MAGIC     * Facility Locations are only matched to the closest Passport Shadow Location (otherwise, a Facility Location could match with multiple Passport Shadow Locations)
# MAGIC   * There is an additional safeguard to address the rare occurrence of two locations that match on Location_ID, but that have distances that are very far apart.

# COMMAND ----------

# MAGIC %sql
# MAGIC 
# MAGIC with final_view as 
# MAGIC 
# MAGIC (
# MAGIC select 
# MAGIC 
# MAGIC id as facility_id
# MAGIC ,company_name
# MAGIC ,market
# MAGIC ,address_id
# MAGIC ,street_address
# MAGIC ,locality
# MAGIC ,region
# MAGIC ,country
# MAGIC ,latitude
# MAGIC ,longitude
# MAGIC ,h3_id_facility_3
# MAGIC ,h3_id_facility_10
# MAGIC ,h3_id_facility_15
# MAGIC ,associated_passport_device_id
# MAGIC ,passport_latitude_shadow
# MAGIC ,passport_longitude_shadow
# MAGIC ,Match_Results
# MAGIC ,distance_in_miles
# MAGIC ,h3_id_shadow_3
# MAGIC ,h3_id_shadow_10
# MAGIC ,h3_id_shadow_15
# MAGIC ,row_number() over (partition by associated_passport_device_id order by distance_in_miles asc) as passport_distance_rank
# MAGIC ,row_number() over (partition by id order by distance_in_miles asc) as facility_distance_rank
# MAGIC 
# MAGIC from
# MAGIC 
# MAGIC match_results_view 
# MAGIC )
# MAGIC 
# MAGIC select 
# MAGIC * 
# MAGIC from final_view
# MAGIC where
# MAGIC 
# MAGIC (
# MAGIC Match_Results = 'Location ID Match'
# MAGIC and distance_in_miles <= 50
# MAGIC )
# MAGIC 
# MAGIC OR
# MAGIC 
# MAGIC (
# MAGIC Match_Results = 'Distance Match'
# MAGIC and passport_distance_rank = 1
# MAGIC and facility_distance_rank = 1
# MAGIC )

# COMMAND ----------

facility_passport_mapping_df = _sqldf

# COMMAND ----------

# MAGIC %md **Final Manual Checks:**
# MAGIC 
# MAGIC https://docs.google.com/spreadsheets/d/1CI0_MNtY1Nh30UipBa-BRAmIor_nfuqWQtbdVpAf9QY/edit?usp=sharing
