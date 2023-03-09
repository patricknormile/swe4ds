{% docs device_id %}
refers to the medium length, 8 digit device id
{% enddocs %}

{% docs shipment_id %}
unique shipment record, foreign key to shipment table
{% enddocs %}

{% docs container_id %}
unique storage asset record, foreign key to container and container group table.
{% enddocs %}

{% docs created_at %}
record insertion time
{% enddocs %}

{% docs updated_at %}
last record update time
{% enddocs %}

{% docs load_dts %}
Data Vault 2.0 mandatory load timestamp. Used for incremental loads.
{% enddocs %}
