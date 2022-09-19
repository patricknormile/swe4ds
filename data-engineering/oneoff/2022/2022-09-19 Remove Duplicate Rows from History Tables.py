# Databricks notebook source
# MAGIC %md
# MAGIC When we migrated the Postgres CDC process from using local storage to using Kinesis for local staging data, we introduced a bug that led to dropped rows. During testing and an eventual re-sync after fixing the bug, we ended up with many duplicate rows in these tables. Although these duplicates are all non-current rows, the extra data could contribute to query slow-downs, especially in large tables like `temperature_excurstion`. This notebook processes each of these tables to remove the duplicate rows.

# COMMAND ----------

# The DESCRIBE TABLE query returns extra rows about table partitioning that
# are only useful for display, so we strip them out here.
def drop_metadata(cols):
    for idx, el in enumerate(cols):
        if el.strip() == '':
            return cols[:idx]

# For the purpose of our query, we only need the non-cdc columns.
def drop_cdc_columns(cols):
    return [col for col in cols if col not in ['__as_of', '__until']]

def drop_extra(cols):
    return drop_cdc_columns(drop_metadata(cols))

# COMMAND ----------

def get_create_sql(db, tbl, col_list):
    return f'''create or replace table `{db}`.`{tbl}_corrected` as (
	with runs as (
	    select
	        {col_list},
	        __as_of,
	        last_value(__until) over (
			        partition by {col_list}
			        rows between current row and unbounded following
			    ) as __until,
	        row_number() over (
			        partition by {col_list}
			        order by __as_of asc
			    ) as row_num
	    from `{db}`.`{tbl}`
	)
	select
	    {col_list}, __as_of, __until
	from runs
	where
	    row_num = 1
);'''

# COMMAND ----------

# Get list of history tables.
df = spark.sql("show tables in prod_bronze like '*__history'")

# Clean up one table at a time.
for row in df.collect():
    columns = spark.sql(f'describe table `{row.database}`.`{row.tableName}`').select('col_name').collect()
    col_names = drop_extra([col['col_name'] for col in columns])
    col_list = ', '.join([f'`{col}`' for col in col_names])
    create_sql = get_create_sql(row.database, row.tableName, col_list)
    spark.sql(create_sql)
    spark.sql(f'create or replace table `{row.database}`.`{row.tableName}` as select * from `{row.database}`.`{row.tableName}_corrected`')
    spark.sql(f'vacuum `{row.database}`.`{row.tableName}`')

# COMMAND ----------

# MAGIC %md
# MAGIC We then validated that the tables are correct, do not have duplicates, and are not missing current rows.
# MAGIC 
# MAGIC Now we can clean up the corrected tables.

# COMMAND ----------

df_corr = spark.sql("show tables in prod_bronze like '*__history_corrected'")
for row in df_corr.collect():
    spark.sql(f'drop table `{row.database}`.`{row.tableName}`')
