# Databricks notebook source
# MAGIC %run "../arm_config"

# COMMAND ----------

ship = pd.read_parquet(os.path.join(asset_path,'arm_shipments_mod_clean_parquet.parquet'))
cherry_ship = ship[ship['product']=='cherry']

# COMMAND ----------

cherry_ship['POD'].value_counts()

# COMMAND ----------

tblch = sql("""
    select * from parsyl.prod_bronze.arm_match_df_consolidated where model = 'average_proba' and product = 'cherry'
    and Destino_final in ('hong kong','shanghai','nansha','keelung','yantian','shekou','kaosiung')
""")
tblch.display()

# COMMAND ----------

by_pod = (tblch
          .groupBy('Destino_final')
          .agg(
              f.sum('Emb').alias('loads'),
              f.sum('clm_line_counter_Finalizado').alias('clms_rejected'),
              f.sum('clm_line_counter_Judicial').alias('clms_judicial'),
              f.sum('clm_line_counter_Pagado').alias('clms_paid'),
              f.sum('clm_line_counter_Recupero').alias('clms_recuperation'),
              f.sum('clm_line_counter_Siniestro').alias('clms_open')
          )
          .sort(col('loads').desc())
         )
by_pod.display()

# COMMAND ----------

by_mth = (tblch
          .withColumn('exp_month_arrive', f.last_day('POD_ETA'))
          .groupBy('exp_month_arrive')
          .agg(
              f.sum('Emb').alias('loads'),
              f.sum('clm_line_counter_Finalizado').alias('clms_rejected'),
              f.sum('clm_line_counter_Judicial').alias('clms_judicial'),
              f.sum('clm_line_counter_Pagado').alias('clms_paid'),
              f.sum('clm_line_counter_Recupero').alias('clms_recuperation'),
              f.sum('clm_line_counter_Siniestro').alias('clms_open')
          )
          .sort(col('exp_month_arrive'))
         )
by_mth.display()
