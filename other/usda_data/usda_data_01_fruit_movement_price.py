# Databricks notebook source
# MAGIC %md 
# MAGIC # USDA Data
# MAGIC ## Fruit Movement & Price
# MAGIC Save the data found here : https://www.ers.usda.gov/data-products/fruit-and-tree-nuts-data/selected-weekly-fruit-movement-and-price/
# MAGIC 
# MAGIC Note - you have to download & save as Excel Workbook for this to work, so file is actually in dbfs/FileStore under public_dir('usda')

# COMMAND ----------

# MAGIC %run "./usda_data_config"

# COMMAND ----------

site_fruit = 'https://www.ers.usda.gov/data-products/fruit-and-tree-nuts-data/selected-weekly-fruit-movement-and-price/'
fruit_xlsx = get_xlsx_file_from_page(site_fruit, 'fruit_movement_price.xlsx','.xlsx')

# COMMAND ----------

fruit_xlsx = os.path.join(public_dir('usda'),'fruit_movement_price.xlsx')
with open(fruit_xlsx, 'rb') as file : 
    notebook = openpyxl.load_workbook(file,read_only=True,data_only=True)
    coms,ship,ret,wk,yr = [],[],[],[],[]
    for ws in notebook.worksheets :
        maxrow, maxcol = ws.max_row, ws.max_column # programmatically figure out which data to include
        commodities = [ws.cell(row=i, column=1).value for i in range(7,30)]
        ship_prices = [ws.cell(row=i, column=14).value for i in range(7,30)]
        retail_prices = [ws.cell(row=i, column=18).value for i in range(7,30)]
        week = [ws.cell(row=4, column=14).value for i in range(7,30)]
        year = [ws.cell(row=5, column=14).value for i in range(7,30)]
        coms.extend(commodities)
        ship.extend(ship_prices)
        ret.extend(retail_prices)
        wk.extend(week)
        yr.extend(year)
df=pd.DataFrame(
    {
        'week':wk,
        'year':yr,
        'commodity':coms,
        'ship_price_per_hundred_weight':ship,
        'retail_price_per_lb':ret
    }
)
df
