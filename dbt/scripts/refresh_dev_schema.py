#!/usr/bin/env python3

##
## Refresh dev schema.
##
## This script ensures that the views in the `dev` schema in Databricks are up to date
## with the bronze tables in Databricks. This relies on the `models/bronze/schema.yml`
## file to determine which tables to create, so if additional bronze tables have been
## created since `bootstrap_schema` was last run, please run it before this script. 
##
## Eventually, we should rely on some other system as the source of truth for our
## schema and query that instead.
##

import yaml
from pathlib import Path
from databricks import sql
from lib.profiles import get_connection_details
from lib.common import exit_with_error
from lib.db import list_tables, create_view

# 1. Get bronze table definitions from ../models/bronze/schema.yml
# 2. Get views from `dev_bronze` schema in databricks
# 3. For each table definition that does not have a corresponding view,
#    issue a "CREATE VIEW" statement.
# 4. TODO: When creating views in the dev schema add some metadata
#    indicating that it is a managed view. As an additional step, remove
#    any managed view that does not have a schema entry.

source_schema = "prod_bronze"
dest_schema = "dev_bronze"

profile_name = "parsyl"
conn_details = get_connection_details(profile_name)

root_dir = Path(__file__).parents[1]
bronze_schema_path = root_dir / "models" / "bronze" / "schema.yml"

with open(bronze_schema_path, 'r') as f:
    content = yaml.safe_load(f)
    prod_source = next(source for source in content['sources'] if source['name'] == 'prod_bronze')
    if prod_source is None:
        exit_with_error(f"Default source not found in {bronze_schema_path}")
    bronze_tables = [table['name'] for table in prod_source['tables']]


conn = sql.connect(**get_connection_details(profile_name))
dev_views = set(list_tables(conn, dest_schema))

for table in bronze_tables:
    if table not in dev_views:
        print(f"Creating view {dest_schema}.{table} from {source_schema}.{table}")
        create_view(conn, dest_schema, table, f"SELECT * FROM `{source_schema}`.`{table}`", {
            'lifecycle_stage': 'bronze',
            'environment': 'dev',
            'source_type': 'delta_table_prod',
            'source_database': source_schema,
            'source_table': table,
        })
