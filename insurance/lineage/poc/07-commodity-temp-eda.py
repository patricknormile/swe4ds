# Databricks notebook source
# MAGIC %pip install googlesearch-python

# COMMAND ----------

# MAGIC %md #Taxonomy
# MAGIC Developed between Faith & Marissa. This is ideally how we would categorize the foods. https://docs.google.com/document/d/1w2eTN8km6EthBafHq5BL8LQ5n5mhiFOvATLerN16ZwE/edit?usp=sharing

# COMMAND ----------

# ROP = All Reduced Oxygen Packaged items including vacuum seal, controlled and modified atmosphere packaging, etc.

{'Seafood':
    ['Fresh Fish',
    'Fresh Shucked Shellfish':
        ['Crustaceans':
            ['Shrimp', 'Crab', 'Lobster'],
        'Mollusks':
            ['Clams', 'Mussels', 'Oysters', 'Scallops', 'Octopus', 'Squid', 'Snail', 'Escargot']],
    'Frozen Fish',
    'Frozen Shellfish':
        ['Crustaceans':
            ['Shrimp', 'Crab', 'Lobster'],
        'Mollusks':
            ['Clams', 'Mussels', 'Oysters', 'Scallops', 'Octopus', 'Squid', 'Snail', 'Escargot']],
    'Live Seafood'
        ['Crustaceans':
            ['Shrimp', 'Crab', 'Lobster'],
        'Mollusks':
            ['Clams', 'Mussels', 'Oysters', 'Scallops', 'Octopus', 'Squid', 'Snail', 'Escargot']],
    'ROP Seafood': 
            ['Pasteurized',
            'Not Pasteurized'],
    'Processed Seafood':
            ['General', 
            'Cured']],
'Meat':
    ['Beef',
    'Lamb',
    'Veal',
    'Pork',
    'Venison',
    'Poultry':
            ['Turkey',
            'Chicken'],
    'Duck',
    'Quail',
    'Processed Meat':
        ['Ham',
        'Sausage',
        'Bacon',	
        'Cured Meat':
            ['Jerky',
            'Deli Meats',
            'Prosciutto']]],
'Eggs':
    ['In Shell',
    'Egg Products'],
'Dairy':
	['Milk':
		['Pasteurized',
         'Non-pasturized'],
	'Cheese':
		['Fresh',
		'Aged'],
	'Yogurt',
	'Butter':
		['Fresh',
		'Frozen']],
'Produce':
    ['Fruit':	
        ['Ethylene Producing': 
            ['Apples (H)', 'Apricots (H)', 'Ripe Avocados (H)', 'Unripe Avocados (L)', 'Green Bananas (L)', 'Ripe Bananas (M)', 'Blackberries (VL)', 'Blueberries (VL)', 'Cantaloupe (M)', 'Cherries (VL)', 'Grapefruit (VL)', 'Grapes (VL)', 'Ripe Kiwifruit (H)', 'Unripe Kiwifruit (L)', 'Lemonds (VL)', 'Limes (VL)', 'Mangoes (M)', 'Melons', 'Honeydew (M)', 'Nectarines (H)', 'Oranges (VL)', 'Papayas (M)', 'Peaches (H)', 'Pears (H)', 'Pineapples (VL)', 'Plums (H)', 'Raspberries (VL)', 'Strawberries (VL)', 'Tangerines (VL)'],
         'Not Ethylene Producing':
            ['Cherries', 'Cranberries', 'Pomegranate'],
        'Ethylene Sensitive':
            ['Ripe Avocados', 'Unripe Avocados (Very)', 'Bananas Green', 'Cantaloupe', 'Grapes', 'Ripe Kiwi', 'Unripe Kiwi (Very)', 'Mangoes', 'Honey Dew', 'Papayas', 'Peaches', 'Pears', 'Plums', 'Watermelon (Very)'],
        'Not Ethylene Sensitive':
            ['Ripe Bananas', 'Blackberries', 'Blueberries', 'Cherries', 'Cranberries', 'Grapefruit', 'Lemons', 'Limes', 'Nectarines', 'Oranges', 'Pineapples', 'Raspberries', 'Strawberries', 'Tangerines'],
        'Processed': 
                ['Juice',
                'Cut Fruit',
                'Dried fruit/Spices']],
    'Vegetables':
            ['Ethylene Producing':
                ['Tomatoes Green (L)', 'Tomatoes Ripe (M)'],
            'Not Ethylene Producing': 
                ['Corn', 'Garlic', 'Ginger', 'Onions'],
            'Ethylene Sensitive':
                ['Beets', 'Broccoli', 'Cabbage', 'Carrots', 'Cauliflower', 'Green Beans', 'Herbs', 'Leeks', 'Lettuce', 'Potatoes', 'Pumpkins', 'Winter and Summer Squash', 'Sweet Potatoes', 'Green Tomatoes'],
            'Not Ethylene Sensitive':
                ['Corn', 'Garlic', 'Ginger', 'Onions', 'Ripe Tomatoes'],
            'Processed':
                ['Juice',
                'Cut Vegetables',
                'Dried Vegetables/Spices']]],
'Refrigerated Ready-To-Eat Foods',
'Canned or dried',
'Frozen Ready-To-Eat Foods',
'Not Food'


# COMMAND ----------

# MAGIC %md ## More general taxonomy
# MAGIC If we can't get this level of detail, we could categorize into the following for ranking. <br>
# MAGIC Although I'm a bit confused about how to figure out some of these. E.g., low humidity. <br>
# MAGIC It also seems like produce is incorporated into not produce (e.g., ethylene sensitive).

# COMMAND ----------

{'Produce':
    ['High Ethylene Sensitivity',
    'Moderate Ethylene Sensitivity',
    'Refrigeration Temperatures ( < 41 F)',
    'Low Humidity',
    'Ethylene Producing'],
'Not Produce':
    ['All refrigerated items ( < 41 F)',
    'ROP Items',
    'Frozen items (< 0 F)',
    'Ethylene sensitive Produce',
    'Other (non-Ethylene produce, room temp goods)']
}

# COMMAND ----------

# MAGIC %md #Product Codes
# MAGIC Can we find a database of product codes to look up a more standardized food name? <br>
# MAGIC No luck so far. Found the UPC code for general mills mini pancakes and it's not the same format as the product code listed in the database.

# COMMAND ----------

# MAGIC %md ## USDA Ag Data Commons
# MAGIC https://data.nal.usda.gov/dataset/usda-branded-food-products-database

# COMMAND ----------

import pandas as pd

df = pd.read_csv("/dbfs/FileStore/shared_uploads/amcdougal@parsyl.com/lineage/product_codes/Products.csv")

# COMMAND ----------

df.shape

# COMMAND ----------

df[df.gtin_upc=='112179000']

# COMMAND ----------

df.manufacturer.value_counts()

# COMMAND ----------

# MAGIC %md # NLP
# MAGIC Can we use NLP to translate the abbreviated commodities into real foods?
# MAGIC Can definitely use it to transalte individual commodities into categories.

# COMMAND ----------

# MAGIC %run "./lineage-config"

# COMMAND ----------

inventory = sqlContext.sql("select * from prod_bronze.lineage_inventory").cache()

# COMMAND ----------

inventory.display()

# COMMAND ----------

products = inventory.select("product_description","warehouse_customer_name", "product_code").toPandas()

# COMMAND ----------

# MAGIC %md - A lot of these products aren't even certain what they are. I can infer that "TUBS - MINT CHOCOLATE CHIP" is ice cream and therefore "TUBS - WILD & RECKLESS" is also ice cream, but that's very difficult for a machine to do. <br>
# MAGIC - Can get some luck googling the description along with the company name or just the description by itself. But then you'd have a new problem of picking out the correct google search result that's a food and translating that into a programatically useful category.

# COMMAND ----------

products.product_description.value_counts()[0:20]

# COMMAND ----------

len(products.product_description.unique())

# COMMAND ----------

products[products.product_description.str.contains("TUBS")].warehouse_customer_name.value_counts()

# COMMAND ----------

products.sample(20)

# COMMAND ----------

# MAGIC %md ## Google Search
# MAGIC Use top result to get the product long description.

# COMMAND ----------

from googlesearch import search

# COMMAND ----------

response = search("WAYNFRM CKN DRUMSTICK FR BLKCV")
for result in response:
    print(result)

# COMMAND ----------

# MAGIC %md # Probe Temps
# MAGIC Can I use the probe temps to start to separate out the foods? <br>
# MAGIC There is of course an assumption that the probe temps are within range and the food isn't incorrectly thawed. But in general that's probably a good assumption. Especially if I take the median probe temp for the good across all shipments.

# COMMAND ----------

# MAGIC %run "./lineage-config"

# COMMAND ----------

inventory = sqlContext.sql("select * from prod_bronze.lineage_inventory").cache()

# COMMAND ----------

inventory.filter((col("average_temperature").isNull()) & (col("front_temperature").isNotNull())).display()

# COMMAND ----------

# MAGIC %md ## Front, middle, back, average temp comparison
# MAGIC Problem: ~30% of the time, the average temperature is not the actual average of the front, middle, and back temps. Which temperature should we use? <br> <br>
# MAGIC - Average temp > 120 is clearly wrong. Up until that point there are average temps up to 115 that are within the range of the front/middle/back temps. After that, they are clearly typos that are more than 3x higher than front/middle/back. Sometimes they are e.g., front temp = 34, avg temp = 3435. Fat finger moment. <br>
# MAGIC - Similar instances for front/middle/back temp. Where to cut it though?

# COMMAND ----------

# Check to see if the temperature columns have roughly similar distributions
retr = lambda field: (inventory
                            .filter((col(field)<100) & (col(field)>-100))
                            .select(field)
                            .dropna()
                            .toPandas()
                            .values
                            .ravel()
                           )

def get_subset_dists(temps: list) : 
    """
    get the distribution of each temperature column
    """
    out = [retr(t) for t in temps]
    return out
    
def compare_dists(temp_list) : 
    """
    make a density plot of the different distributions
    """
    dists = get_subset_dists(temp_list)
    fig, ax = plt.subplots(figsize=(10,5))
    for i in dists:
        sns.kdeplot(i, ax=ax)
    leg = temp_list
    plt.legend(leg)
    plt.show()

compare_dists(['average_temperature','middle_temperature','front_temperature','back_temperature'])

# COMMAND ----------

inventory.select('average_temperature','middle_temperature','front_temperature','back_temperature').describe().display()

# COMMAND ----------

# MAGIC %md ## Fill avg temp

# COMMAND ----------

import math
def count_notnull(x):
    if pd.isna(x):
        return 0
    else: 
        return 1
count_notnull = f.udf(count_notnull)

def sum_notnull(x):
    if pd.isna(x):
        return 0
    else:
        return x
sum_notnull = f.udf(sum_notnull)

inv_clean = (inventory
                .withColumn("num_notnull",
                           (count_notnull(col("front_temperature")) + count_notnull(col("middle_temperature")) + count_notnull(col("back_temperature"))))
                .withColumn("temp_sum",
                           (sum_notnull(col("front_temperature"))+sum_notnull(col("middle_temperature"))+sum_notnull(col("back_temperature"))))
                .withColumn("average_temperature",
                           f.when((col("average_temperature").isNull() & (col("num_notnull") > 0)), col("temp_sum")/col("num_notnull"))
                            .otherwise(col("average_temperature"))))

inv_goods = (inv_clean
                .groupby("product_code","product_description","warehouse_customer_name")
                .agg(
                    f.sum("quantity").alias("quantity"),
                    f.expr('percentile(average_temperature, 0.5)').alias("avg_temp"),
                    f.count(col("average_temperature")).alias("num_temps"),
                    f.count("*").alias("num_records"))
                .withColumn('storage_class',
                    f.when(col('avg_temp') < lit(0), lit('ultra cold'))
                    .when(col('avg_temp') < lit(32), lit('frozen'))
                    .when(col('avg_temp') < lit(41), lit('fresh'))
                    .when(col('avg_temp') >= lit(41), lit('not refrigerated'))
                    .otherwise(lit('no_temp')))).cache()

# COMMAND ----------

inv_goods.display()

# COMMAND ----------

inv_goods.groupBy("storage_class").agg(f.count("*").alias("num_rows")).display()

# COMMAND ----------

# MAGIC %md ### No Temperature
# MAGIC My general thought is that things with no temp represent dried goods / non-perishible goods. However, a lot of the items with missing temps appear to be random. Not clear why they're missing. Perhaps the thing to do with these is to make a statistic for the dashboard about fraction of goods missing temperature readings.

# COMMAND ----------

inv_goods.filter((col("storage_class").isin(["no_temp"])) & (col("num_records")>50)).display()

# COMMAND ----------

# MAGIC %md ### Not refrigerated
# MAGIC Generally appears to be baked goods, sauces, baking supplies. There are also a lot of meat byproducts (e.g., beef intestine, bone, etc.). Some of the beef it's not clear that it's meant to be not refrigerated but presumably it's ok because Lineage is accepting many warm pallets of it. Unless we're exposing a mistake in their acceptance criterea. Might have to be a risk we take.

# COMMAND ----------

inv_goods.filter((col("storage_class").isin(["not refrigerated"])) & (col("num_records")>50)).display()

# COMMAND ----------

# MAGIC %md ### Fresh
# MAGIC This is the most complicated category. It includes most of the produce, a lot of the meat. It is generally the riskiest category. <br>
# MAGIC Perhaps the best strategy is to separate out goods by temp and then focus most of our efforts on categorizing the fresh products. <br> <br>
# MAGIC 
# MAGIC - Produce: the most important becaues it is significantly more risky than other refrigerated goods because of the potential ethylene sensitivity.
# MAGIC   - Break into sub groups based on ethylene sensitivity.
# MAGIC   - Low humidity produce?
# MAGIC - Seafood: ROP items have special temp requirements, < 38 F. Generally riskier than standard seafood because need to be kept in low O2 packaging so more delicate in transport.

# COMMAND ----------

inv_goods.filter((col("storage_class").isin(["fresh"])) & (col("num_records")>50)).display()

# COMMAND ----------

# MAGIC %md ### Frozen
# MAGIC In general, frozen is frozen. As long as it stays frozen, it will be accepted.

# COMMAND ----------

inv_goods.filter((col("storage_class").isin(["frozen"])) & (col("num_records")>50)).display()

# COMMAND ----------

# MAGIC %md ### Ultra Frozen
# MAGIC In general, we believe that very frozen goods are less risky than frozen goods because they take longer to thaw in the event of a power failure. Can we quantify how much less risky?

# COMMAND ----------

inv_goods.filter((col("storage_class").isin(["ultra cold"])) & (col("num_records")>50)).display()

# COMMAND ----------


