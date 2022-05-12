/*this one will grab device id, temperature data, humidity data, and human-readable upload date from the data lake.
subsequent gold table will join shipment to this one, and grab shipment ids, company ids, 
shipment start/end dates and start/end months, and tag each shipment as having data offloaded or not offloaded */
select
    device_id,
    profile_id,
    temperature,
    lux,
    humidity,
    event_datetime as date_time,
    year_month
    
from 
    {{ source(env_schema('bronze'), 'device_data') }}
