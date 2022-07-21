{% docs table_stakeholder_mapping %}

This model details the companies associated with individual shipments in various capacities. 

Shipments will have one company associated with them in the shipment table. This company is typically considered the 'owner' of the shipment. 

However, shipment 'owners' may also have stakeholders that have requested visibility into shipments for a variety of reasons. The shipment owner
may be a supplier and a listed stakeholder may be a receiver, or a listed stakeholder may act as a coordinator between the supplier and the reciever,
and would therefore require visibility into a given shipment, even if the coordinator does not necessarily own the shipment. 

Not every shipment will necessarily participate in this structure of 'supplier', 'receiver', and 'stakeholder', but many do. 

Additionally, a single company may hold multiple roles. 

### Possible Relationships

- Stakeholder: This company has visibility into shipments upon which it is listed as a 'stakeholder'. Stakeholders are often (but not always) involved
with both suppliers and receivers, and often act as coordinators between suppliers and receivers. Also referred to as a 'buyer'. 

- Supplier: This company has visibility into shipments as well, though likely not as many shipments as any stakeholders with whom it has a relationship. 
Suppliers may or may not purchase devices directly from Parsyl, in fact, many use devices from Parsyl because their stakeholders have asked them to. 

- Receiver: This company has visibility into shipments as well, though likely not as many shipments as any stakeholders with whom it has a relationship. 
Receivers may or may not purchase devices directly from Parsyl, in fact, many use devices from Parsyl because their stakeholders have asked them to. 

{% enddocs %}
