from enum import Enum
from delta.tables import DeltaTable
from pyspark.sql import DataFrame
from databricks.sdk.runtime import *

RunMode = Enum('RunMode', ['INCREMENTAL', 'FULL_REFRESH', 'DEBUG'])

def parse_run_mode(input_mode: str) -> RunMode:
    if input_mode == 'Incremental':
        return RunMode.INCREMENTAL
    elif input_mode == 'Full Refresh':
        return RunMode.FULL_REFRESH
    elif input_mode == 'Debug':
        return RunMode.DEBUG
    else:
        raise NameError('Invalid RunMode variant')

def perform_load(source_df: DataFrame, target_tbl: str, pkey_col: str, run_mode: RunMode):
    if run_mode == RunMode.DEBUG:
        print("Not creating table in debug mode.")

    elif run_mode == RunMode.INCREMENTAL:
        target = DeltaTable.forName(spark, target_tbl)
        target.alias("target") \
            .merge(
                source_df.alias("updates"),
                f"target.{pkey_col} = updates.{pkey_col}"
            ) \
            .whenMatchedUpdateAll() \
            .whenNotMatchedInsertAll() \
            .execute()
        print(f"Performed incremental update of {target_tbl}")

    elif run_mode == RunMode.FULL_REFRESH:
        source_df \
            .write \
            .format('delta') \
            .mode('overwrite') \
            .saveAsTable(target_tbl)    
        print(f"Performed full refresh of {target_tbl}")
        
    else:
        raise NameError("Invalid variant of RunMode")