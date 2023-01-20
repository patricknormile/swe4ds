# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

# MAGIC %md
# MAGIC # Big claims table
# MAGIC
# MAGIC Explode matches to link with all shipments
# MAGIC
# MAGIC Calculate claim rate per container

# COMMAND ----------

from pyspark.sql.types import FloatType
def fix_temp(x) :
    """
    fix known errors with regex
    to be turned into numeric w/ pyspark udf
    """
    x = str(x)
    test = r"^-\d-\d$"
    if re.match(test, x) is not None :
        return x[0] + re.sub('-','.',x[1:])
    test = r"^-0$"
    if re.match(test,x) is not None :
        return re.sub('-','',x)
    test = r"^-0{1,2}[1-9]+$"
    if re.match(test,x) is not None :
        return re.sub(r'0{1,2}','',x)
    test = r"^0[1-9]+"
    if re.match(test,x) is not None :
        return x[1:]
    test = r"^-0[1-9].\d$"
    if re.match(test,x) is not None :
        return re.sub('0','',x,1)
    else :
        return x
fix_temp_udf = udf(fix_temp, StringType())

match_df = spark.read.format('delta').table('parsyl.prod_bronze.arm_match_df_consolidated').withColumn('Emb',f.when(col('Emb')!=0,col('Emb')).otherwise(lit(1)))
clms_in = spark.read.format('delta').table('parsyl.prod_bronze.arm_claims_complete_cleaned')
ship_in = spark.read.format('delta').table('parsyl.prod_bronze.arm_shipments_excel_source_cleaned')

cols_select = ['ship_id','direct','POL_ETD','Region_POD','Equipo','Atmosfera','Temp','Vent','Vent_CBM','CO2','O2','Emb_line']
explode_match = match_df.withColumn('shipment_id',f.explode('shipments_included'))
ship_adtl = (ship_in
             .withColumn('direct', f.when(col('Transbordo')=='Directo',lit(1)).otherwise(lit(0)))
             .withColumn('Temp',fix_temp_udf(col('Temp')).cast(FloatType()))
             .withColumn('Emb_line', f.when(col('Emb')!=0, col('Emb')).otherwise(lit(1)))
             .select(cols_select)
            )

match_adtl = explode_match.join(ship_adtl, explode_match['shipment_id']==ship_adtl['ship_id'])

# modify all claims fields to be claims rates per shipment (embarque)
sufxs = [r'_Finalizado',r'_Judicial',r'_Pagado',r'_Recupero',r'_Siniestro',r'_All']
expr = r"("+r"|".join(sufxs)+r")$"
claim_cols = [x for x in match_adtl.columns if len(re.findall(expr,x))==1]
other_cols = [x for x in match_adtl.columns if len(re.findall(expr,x))!=1]
renamed_claim_cols = [x + '_rate' for x in claim_cols]
match_rate = (match_adtl
              .select(other_cols + [(col(x) / col('Emb').cast(FloatType())).alias(y)
                                   for x,y in zip(claim_cols, renamed_claim_cols)])
             )


# persist table
table_name = 'parsyl.prod_bronze.arm_match_df_expanded'

(match_rate
 .write
 .format('delta')
 .mode('overwrite')
 .saveAsTable(table_name)
)
