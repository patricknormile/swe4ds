# Databricks notebook source
# MAGIC %run "./usda_data_config"

# COMMAND ----------

ppi_table_spark = sql('select * from dbt_pnormile_silver.bls_producer_price_index')
ppi_table = ppi_table_spark.toPandas()
item_table = sql('select * from parsyl.prod_bronze.bls_item_mapping').toPandas()

# COMMAND ----------

ppi_table.shape

# COMMAND ----------

id_table = ppi_table[ppi_table['group_id']=='ID5']
fd_table = ppi_table[ppi_table['group_id']=='FD']
food_tables = ppi_table[ppi_table['group_id']=='01']

# COMMAND ----------

import matplotlib.pyplot as plt
import seaborn as sns

def compare_line_plot(data,x='year_month',y='adjusted_index_value',hue='item_name') :
    plt.figure(figsize=(10,8))
    sns.lineplot(data=data, x=x,y=y,hue=hue)
    plt.show()
compare_line_plot(id_table,)

# COMMAND ----------

compare_line_plot(fd_table,)

# COMMAND ----------

compare_line_plot(food_tables[food_tables['hierarchy_level']=='1'],hue='item_name')

# COMMAND ----------

citrus_names=['Grapefruits','Lemons', 'Valencia oranges', 'Navel oranges', 'Tangerines','Tangelos']
compare_line_plot(food_tables[food_tables['item_name'].isin(citrus_names)],hue='item_name')

# COMMAND ----------

food_groups = food_tables[~food_tables['item_code_4'].isna()]['item_code_4'].unique()
for g in food_groups :
    subdf = food_tables[(food_tables['hierarchy_level']=='6')&(food_tables['item_code_4']==g)]
    compare_line_plot(subdf)

# COMMAND ----------

dts_want = [datetime(2022,1,31),datetime(2022,10,31)]
#food_tables['year_month']=pd.to_datetime(food_tables['year_month'])
jan_now = food_tables[(food_tables['year']==2022) & (food_tables['month'].isin([9,1]))]
jan_now.sort_values(['series_id','month'],ascending=[True,True],inplace=True)
jan_now['pct_change'] = jan_now.groupby('series_id')['adjusted_index_value'].pct_change()
change_2022 = jan_now[~jan_now['pct_change'].isna()]
change_2022['pct_change'].hist()

# COMMAND ----------

pd.concat([change_2022.sort_values('pct_change').head(),change_2022.sort_values('pct_change').tail()])
