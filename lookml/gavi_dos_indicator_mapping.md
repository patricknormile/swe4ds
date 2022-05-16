# GAVI DOS Indicator Mapping

## Indicator Explanation
The official global health indicators for the GAVI and DOS expansions may be found in [this Google sheet.](https://docs.google.com/spreadsheets/d/1GuMmQ89bhr2WKPflyysc7HCEbLl_FKgN1JVuAQsEng4/edit?usp=sharing)
This documentation page will explain the connection between indicators whose data source is marked as 'Parsyl Data Analytics' with tiles on the GAVI/DOS dashboard.

In general, each country may have devices covered under the GAVI grant, DOS grant, or both. To differentiate, use the 'Country Grant' filter at the top of the dashboard. The filter defaults to 'is any value', but may be changed according to your needs. All countries are listed in the dropdown filter using the first word in their name (Ex: Burkina Faso becomes burkina), an underscore, and then the abbreviation of the grant they are associated with. For example, devices deployed in Burkina Faso under the DOS grant will be listed as burkina_dos in the Country Grant filter.

You may also change the filter to a different matching criteria in order to look at all countries associated with a particular grant. To do this, click on the Country Grant filter, then click on the "is" section of the dropdown menu, and select 'contains' from the list. You may then type 'dos' or 'gavi' in the field that defaults to 'any value', click the 'update' button in the corner, and the dashboard will update to show all DOS or all GAVI related data. The same procedure may be followed to view aggregate data for one country that has devices covered under both grants.

## Indicators and Tile Links
### GAVI Indicators
##### N.B. see above instructions for viewing GAVI data in aggregate instead of country by country.
* Indicator Description:  # of temperature excursions over time, CCE performance, recorded cause of alarm and actions taken
    * Dashboard Tile Link: Section 3: Excusion Data. This tile does not include action/resolution data as of now, but both graphs track the average number of excursions per device per shipment, and average excursions per device per container, over a customizable time frame. Excursion data may also be filtered into above spec or below spec excursions by choosing one of those values from the 'Exc Type' filter.
* Indicator Description: Uptime of CCE: time spent with in recommended range of 2-8C.
    * Dashboard Tile Link: Section 4: Time in Temp Ranges. Both the Shipments and Storage graphs in this section show the proportion of time spent in and out of the 2-8C temperature range on a monthly basis.
* Indicator Description: Average # of temperature excursions during first [3] months of project compared to last [3] months of project, with disaggregation by transportation modality (truck, motorbike, boat, vaccine carrier) and destination/distance (origin-to-destination)
    * Dashboard Tile Link: Section 3: see description in first bullet. This excursion graph may be filtered by origin and destination as well. Transit modality data is not currently available, as of 4/13/22.
* Indicator Description: % of sites being monitored by Parsyl with data available on Parsyl web platform
    * Dashboard Tile Link: Section 1: Count data. The last tile, 'facility count' counts the number of unique facilities overall and is filterable by Country Grant. Facility refers to any place in the web app that has only individual assets 'underneath' it in the storage hierarchy.

### DOS Indicators
##### N.B. see above instructions for viewing DOS data in aggregate instead of country by country.
* Indicator Description: Minimum of 20 million data points collected by Trek sensing devices.
    * Dashboard Tile Link: Section 1: Count Data. Contains counts of shipment related and storage-related temperature points in separate tiles, which may be added together to yield the total number of temperature points.
* Indicator Description:  # of temperature excursions over time, CCE performance, recorded cause of alarm and actions taken
    * Dashboard Tile Link: Section 3: Excusion Data. This tile does not include action/resolution data as of now, but both graphs track the average number of excursions per device per shipment, and average excursions per device per container, over a customizable time frame. Excursion data may also be filtered into above spec or below spec excursions by choosing one of those values from the 'Exc Type' filter.
* Indicator Description: Uptime of CCE: time spent with in recommended range of 2-8C.
    * Dashboard Tile Link: Section 4: Time in Temp Ranges. Both the Shipments and Storage graphs in this section show the proportion of time spent in and out of the 2-8C temperature range on a monthly basis.
* Indicator Description: Average # of temperature excursions during first [3] months of project compared to last [3] months of project, with disaggregation by transportation modality (truck, motorbike, boat, vaccine carrier) and destination/distance (origin-to-destination)
    * Dashboard Tile Link: Section 3: see description in first bullet. This excursion graph may be filtered by origin and destination as well. Transit modality is not currently available as of 4/13/22.
