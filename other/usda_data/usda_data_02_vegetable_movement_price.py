# Databricks notebook source
# MAGIC %md 
# MAGIC # USDA Data
# MAGIC ## Vegetable Movement & Price
# MAGIC Save the data found here : https://www.ers.usda.gov/data-products/vegetables-and-pulses-data/selected-weekly-fresh-market-vegetable-movement-and-price/

# COMMAND ----------

# MAGIC %run "./usda_data_config"

# COMMAND ----------

site_veg = 'https://www.ers.usda.gov/data-products/vegetables-and-pulses-data/selected-weekly-fresh-market-vegetable-movement-and-price/'
veg_xlsx = get_xlsx_file_from_page(site_veg, 'veg_movement_price.xlsx','.xlsx')

# COMMAND ----------

with open(veg_xlsx, 'rb') as file : 
    notebook = openpyxl.load_workbook(file,read_only=True,data_only=True)
    coms,ship,ret,wk,yr = [],[],[],[],[]
    for ws in notebook.worksheets :
        maxrow, maxcol = ws.max_row, ws.max_column # programmatically figure out which data to include
        commodities = [ws.cell(row=i, column=1).value for i in range(7,29)]
        ship_prices = [ws.cell(row=i, column=13).value for i in range(7,29)]
        retail_prices = [ws.cell(row=i, column=17).value for i in range(7,29)]
        if ws.cell(row=5, column=13).value == 'Price' : 
            week = [ws.cell(row=3, column=13).value for i in range(7,29)]
            year = [ws.cell(row=4, column=13).value for i in range(7,29)]
        else : 
            week = [ws.cell(row=4, column=13).value for i in range(7,29)]
            year = [ws.cell(row=5, column=13).value for i in range(7,29)]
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

# COMMAND ----------

df=df[(df['year'].isin([2020,2021,2022]))&(~df['commodity'].isna())]
df = df[(~(df.commodity.str.contains('Select')))&(~(df.commodity.str.contains('-- = not')))]

# COMMAND ----------

df
