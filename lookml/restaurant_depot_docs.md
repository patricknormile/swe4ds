# Restaurant Depot Docs

Please reference the [Shipment Underwriting Documentation](https://parsyl.cloud.looker.com/projects/parsyl/documents/uw_shipments_docs.md) for specific information on the tables involved in creating this dashboard--they are identical to the tables in the Shipment Underwriting dashboard.

Please reference the [Restaurant Depot Spec Sheet](https://docs.google.com/spreadsheets/d/1_Iz5Zc2LyxkIgg9Yo9yMxzzdbfDZxTGmrzkWzKJG2Ck/edit?usp=sharing) for information on the specifications for this dashboard, constructed in June 2022.

This document serves to fill in explanatory gaps that are excessive to put in the dashboard itself, but may be useful in some cases.
# Overall Performance Indicators

This section provides high-level performance information in the form of single-tile metrics.

The overall shipment count will lag behind what the web app shows. This is because Looker will only count shipments that have a stop time and data available, and the web app will count shipments that have just been created, and not necessarily shipments that don't have uploads or stop times.

Average shipment duration is shown as a fraction of a day. Most Restaurant Depot shipments are completed in less than a day.

Alarms are averaged per shipment and not per device because Restaurant Depot exclusively uses one device per shipment.

The overall percentage of shipments with an alarm is calculated by counting the number of shipments with at least one alarm and dividing it by the total number of shipments.

Average time out of spec is in minutes and calculated by averaging per shipment since Restaurant Depot only uses one device per shipment.

The overall time above/below spec is also in minutes and averaged per shipment, and is further broken out into above and below spec excursions.


# Shipment Volume

For Restaurant Depot, shipment volume is only broken out monthly and by destination, and it is not broken out by origin or route. This is because for the June 2022 analysis, Parsyl only monitors Restaurnt Depot shipments leaving from a single origin (Houston), so breakouts by origin and route are not necessary.
