from pathlib import Path
import sys
import os
sys.path.append(os.path.abspath('../../../../shared'))

from dbenv import db_name, project_dir

db_silver = db_name('silver')

project_path = project_dir('shipments/non-gh')
Path(project_path).mkdir(parents=True, exist_ok=True)

curated_shipments_location = project_path + '/be_sz_labeled_shipments.p'
curated_ts_location = project_path + '/be_sz_labeled_ts.p'

labeled_sample_shipments_location = project_path + '/labeled_sample_shipments.p'
labeled_sample_ts_location = project_path + '/labeled_sample_ts.p'

def get_time_series_data(spark, device_ids):
    return spark.sql(f'''
        with timeframes as (
            select
                date_format(s.departed_at, 'yyyyMM') as start_year_month,
                date_format(s.arrived_at, 'yyyyMM') as end_year_month
            from
                {db_silver}.shipment s
                inner join {db_silver}.shipment_device sd on s.id = sd.shipment_id
            where
                sd.device_id in ({str(device_ids)[1:-1]})
        )
        select
            device_id,
            recorded_at,
            temperature
        from
            {db_silver}.device_data
        where
            device_id in ({str(device_ids)[1:-1]})
            and has_temperature
            and temperature is not null
            and year_month between (
                select min(start_year_month) from timeframes
            ) and (
                select max(end_year_month) from timeframes
            )
    ''').toPandas()
