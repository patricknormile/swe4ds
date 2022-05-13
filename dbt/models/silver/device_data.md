{% docs table_device_data %}
This model contains the device readings uploaded from all Parsyl devices.

This table is ultimately derived from the raw device uploads that are stored in
S3. More details regaring provenance and upstream processing can be found in the
[data team
documentation](https://docs.data.parsyl.com/data-engineering/device-data/).

### Filtering

This model filters quite a bit of data out of of the [upstream
table](/#!/source/source.parsyl.prod_bronze.device_data):

- Any reading from a known test device (see, e.g.
  [battery_test_device](/#!/source/source.parsyl.prod_bronze.battery_test_device)).
- Any reading that is associated with a shipment or container belonging to a
  test company.
- Readings that were processed more than ~3 months after being taken. These
  often come from test data or devices with mis-set clocks.

### Augmentation

We use the `type` field to derive both a human-readable `record_type` as well as
boolean columns `has_temperature`, `has_humidity`, and `has_light` indicating
whether the row contains the given type of sensor reading.

The name of each record identifier was taken from the [Data Logger Formats
spreadsheet](https://docs.google.com/spreadsheets/d/19_QJZCkjPr-7mBcoJMwoeBqNdEaSZaIfB-yZ0KyeIVI). The exact mapping is given below:

| ident (decimal) | ident (hex) | record_type |
| --------------- | ----------- | ----------- |
| `0`  | `0x00` | temperature reading |
| `1`  | `0x01` | humidity reading |
| `2`  | `0x02` | shock event summary |
| `3`  | `0x03` | battery reading - v2 |
| `4`  | `0x04` | light reading |
| `5`  | `0x05` | battery reading - v1 |
| `6`  | `0x06` | events |
| `7`  | `0x07` | epoch update event |
| `8`  | `0x08` | light event summary |
| `9`  | `0x09` | gps reading |
| `10` | `0x0A` | shipment reset request |
| `11` | `0x0B` | shipment ended via switch |
| `12` | `0x0C` | silent mode toggled |
| `13` | `0x0D` | switch/temp failsafe activated |
| `14` | `0x0E` | gps blackout ended |
| `15` | `0x0F` | battery + temperature reading |
| `30` | `0x1E` | gps metrics |
| `31` | `0x1F` | system metrics |
| `34` | `0x22` | temperature + humidity + light reading |
| `35` | `0x23` | temperature + humidity reading |

{% enddocs %}
