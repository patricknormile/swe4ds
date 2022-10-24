{% set device_ping_relations = get_relations_like('prod_bronze', 'device_ping_20*') %}
with source as (
    {% for relation in device_ping_relations -%}
        select * from {{ relation }}
        {% if not loop.last -%}
            union all
        {% endif -%}
    {%- endfor -%}
)

select
    {{dbt_utils.star(from=source('prod_bronze', 'device_ping__history'), except=["__as_of", "__until"])}},
    cast(`metadata` : `batteryVoltage` as integer) as `battery_voltage`,
    cast(`metadata` : `bytesTransmitted` as integer) as `bytes_transmitted`,
    cast(`metadata` : `connectionUptime` as integer) as `connection_uptime`,
    cast(`metadata` : `expectedNextPingInterval` as integer) as `expected_next_ping_interval`,
    cast(`metadata` : `gatewayId` as integer) as `gateway_id`,
    cast(`metadata` : `longestNetworkOutage` as integer) as `longest_network_outage`,
    cast(`metadata` : `networkConnectivity` as float) as `network_connectivity`,
    cast(`metadata` : `networkDisconnects` as integer) as `network_disconnects`,
    cast(`metadata` : `networkMonitoringInterval` as integer) as `network_monitoring_interval`,
    cast(`metadata` : `networkState` as string) as `network_state`,
    cast(`metadata` : `powerState` as string) as `power_state`,
    cast(`metadata` : `signalStrength` as integer) as `signal_strength`,
    cast(`metadata` : `systemUptime` as integer) as `system_uptime`,
    cast(`metadata` : `time` as integer) as `device_time`,
    cast(`metadata` : `treksSeenRecently` as integer) as `treks_seen_recently`,
    cast(`metadata` : `version` as integer) as `version`
from
    source
where
    __until is null
