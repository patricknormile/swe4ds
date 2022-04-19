#!/usr/bin/env python3

##
# Bootstrap DBT schema.
##
# This script loads the (bronze) table definitions from databricks and outputs YAML suitable for
# including in a schema.yml file.
##

import glob
import yaml
from pathlib import Path
from databricks import sql
from lib.profiles import get_connection_details
from lib.db import describe_table, list_tables

profile_name = "parsyl"
bronze_database = "prod_bronze"

# Get list of tables to exclude.
# NOTE [exclude tables]:
# When we evaluated Databricks, we imported all tables into the default database, and we put transformed
# tables/views in the same default database. Until we re-organize the data store, we need to exclude the
# transformed tables from the source that we generate.
# TODO: Remove this code when all silver and gold tables are stored in a separate database from bronze tables.
exclude_tables = []
root_dir = Path(__file__).parents[1]
models_dir = root_dir / "models"
seeds_dir = root_dir / "seeds"

for file in glob.iglob(str(models_dir / "**/*.sql"), recursive=True):
    exclude_tables.append(Path(file).stem)

for file in glob.iglob(str(seeds_dir / "**/*.csv"), recursive=True):
    exclude_tables.append(Path(file).stem)

conn = sql.connect(**get_connection_details(profile_name))

tables = list_tables(conn, bronze_database)

schema = [describe_table(conn, bronze_database, table)
          for table in tables if table not in exclude_tables]

dbt_properties = {
    'version': 2,
    'sources': [{
        'name': bronze_database,
        'tables': schema,
    }]
}

print(yaml.safe_dump(dbt_properties, None))
