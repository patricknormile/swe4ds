# Databricks notebook source
# MAGIC %md # Move files from pnormile path to prod_bronze

# COMMAND ----------

# MAGIC %run "../arm_config"

# COMMAND ----------

import logging
    
def copy_directory(original_location: str, new_location_base: str) : 
    """
    copy files from directory over to new space
    """
    end_path = os.path.abspath(original_location).split('/')[-1]
    new_location = os.path.join(new_location_base, end_path)
    if '#' in new_location or ':' in new_location : 
        new_location = new_location.replace('#','').replace(':','')
    try : 
        Path(new_location).mkdir(parents=True)
    except : 
        logging.info(f"{new_location} exists and will be overwritten")
    finally:
        try : dbutils.fs.cp(original_location, new_location, recurse=True)
        except : pass
    return new_location

def copy_all_directories(directories, new_location_base) : 
    """
    loop through all & paste
    """
    for item in directories : 
        new_dir = copy_directory(item, new_location_base) 
        print(f"{new_dir} created & populated")
        
def main() : 
    logging.basicConfig(format='%(asctime)s - %(message)s', level=logging.INFO)
    arm_path = public_dir('arm')
    assert 'pnormile' in arm_path, "This script is designed to run on Patrick's workspace"
    client_dirs = [x.replace('dbfs:','') for x in files_under(arm_path.replace('/dbfs','')) if '/client_' in x]

    paste_location = '/tables/prod_bronze/parsyl/prod_bronze/arm/web_portal'
    
    try : 
        Path(paste_location).mkdir(parents=True)
    except : 
        logging.info(f"{paste_location} exists, will not overwrite")
    finally :     
        copy_all_directories(client_dirs, paste_location)
    return True

if __name__ == '__main__' : 
    main()
