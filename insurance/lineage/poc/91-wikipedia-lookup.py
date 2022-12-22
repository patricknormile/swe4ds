# Databricks notebook source
# MAGIC %pip install wikipedia-api

# COMMAND ----------

# MAGIC %run "./lineage-config"

# COMMAND ----------

import wikipediaapi, time
from warnings import warn
from json import JSONDecodeError
wiki_wiki = wikipediaapi.Wikipedia('en')

import re
def fix_str(x, stopwords=['inc','llc','co']) : 
    """
    make word more searchable for wiki if needed
    """
    xlower = x.lower()
    xnopunc = re.sub(r'[^\w\s]', '', xlower)
    remove = '|'.join([f"({q})" for q in stopwords])
    xrm = re.sub(remove, '', xnopunc)
    xtrim = xrm.strip()
    return xtrim


with open(os.path.join(lineage_project_dir, 'lineage_customers.pkl'), 'rb') as file :
    customers = pickle.load(file)

wiki_summary = {}
for i in customers :
    try : 
        time.sleep(1)
        page = wiki_wiki.page(i)
        tval = page.exists()
        summ = page.summary
    except JSONDecodeError : 
        time.sleep(3)
        page = wiki_wiki.page(i)
        tval = page.exists()
        summ = page.summary
    except : 
        warn(f'{i} did not work')
    if tval :
        wiki_summary[i] = summ
    else : 
        try : 
            time.sleep(1)
            page = wiki_wiki.page(fix_str(i))
            tval = page.exists()
            summ = page.summary
        except JSONDecodeError : 
            time.sleep(3)
            page = wiki_wiki.page(fix_str(i))
            tval = page.exists()
            summ = page.summary
        except : 
            warn(f"{i} did not work in fixed phase",)
        if tval : 
            wiki_summary[i] = summ

            
with open(os.path.join(lineage_project_dir,'wikipedia_customer_desc.pkl'), 'wb') as file : 
    pickle.dump(wiki_summary, file, protocol=pickle.HIGHEST_PROTOCOL)
print(len(wiki_summary))

# COMMAND ----------

import pickle
wiki_summary = pickle.load(open("/dbfs/FileStore/projects/users/pnormile/lineage/wikipedia_customer_desc.pkl","rb"))

# COMMAND ----------

wiki_summary

# COMMAND ----------


