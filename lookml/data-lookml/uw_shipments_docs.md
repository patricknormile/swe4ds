# Shipment Underwriting-Involved Tables and Fields

This documentation lists and explains the contents of the tables and fields involved in creating the "Insurance" explore. All tables and fields are from the data lake and the Postgres Parsyl DB.

Fields described as 'derived in dbt' have been constructed programatically by the data team with internal approval. Questions on those fields should be directed to Faith Lierheimer.

Fields displayed in the Explore will be referred to as either "useful for fact finding" or "useful for aggregate analysis" in order to clarify their intended utility.

Fields marked as "useful for fact finding" should be used when trying to find more detailed context information about a shipment that may not fit an aggregate analysis, or may only apply to a few shipments.

Fields marked as "useful for aggregate analysis" should be used when trying to answer any type of analytical question, where the field's contents will apply to several shipments.

Fields may be chosen in any combination and from any table.

## Device Table: Used in Explore for device ID numbers only.
* ID: mid-length device ID is only field displayed. This is useful for device level analysis and assessing device volume. Use the 'count distinct' aggregation option in the 3 dot dropdown next to this field to find device volume. Useful for fact finding or aggregate analysis.

## Shipment Table: Used in Explore for analysis of and context information about shipments.
* Description: field is infrequently populated, but it may have useful information regarding goods, airway bills, and other context info otherwise not available. Useful for fact-finding.
* Destination: field is often populated but not always. It is free-text and may provide more detail as to a shipment's destination than the 'destination_country' field. Useful for fact finding or aggregate analysis.
* End Date (Time, Month, Date, Quarter): refers to shipment arrival date, or "stop time". This field refers to UTC time only and no other specific time zone. Useful for aggregate analysis.
* Goods: field is often populated, but not always. It is free-text and may provide more detail as to the goods a shipment is carrying than the broader "goods category". May be used in aggregate analysis, more useful for fact-finding.
* Goods Category: field is often populated, but not always. This field is derived in dbt, and provides 10 highly broad goods categories meant to encompass as many goods as possible. Useful for aggregate analysis.
* ID: refers to individual shipment record. This field is useful for shipment level analysis and assessing shipment volume. Use the 'count distinct' aggregation option in the 3 dot dropdown next to this field to find shipment volume. Useful for fact finding or aggregate analysis.
* Name: field is infrequently populated, but may have useful information regarding goods, airway bills, and other context info otherwise not available. Useful for fact-finding.
* Origin: field is often populated but not always. It is free-text and may provide more detail as to a shipment's origin than the 'origin_country' field. Useful for fact finding or aggregate analysis.
* Shelf Life Lost: field is sometimes populated. This is calculated in the back end of Parsyl's database, and should only be used when performing analysis on finfish, as the formula is not relevant to any other goods as of May 2022. Useful for aggregate analysis.
* Start Date (Time, Month, Date, Quarter): refers to shipment departure date, or "start time". This field refers to UTC time only and no other specific time zone. Useful for aggregate analysis.
* Shipment Duration (Hours, Days): calculates the duration of a shipment, both in hours and days. Useful for aggregate analysis.
* Origin Country: derived field in dbt, accurate for non-African countries. This field takes the entry in the origin field and extracts the country only. Useful for aggregate analysis.
* Destination Country: derived field in dbt, accurate for non-African countries. This field takes the entry in the destination field and extracts the country only. Useful for aggregate analysis.
* First Conveyance: derived field in dbt, 90% accurate. This field assigns a means of conveyance for the first leg of a shipment, based on the knowledge of the Customer Success and Sales teams, collected in April 2022. Useful for aggregate analysis.

## Temperature Excursion Table: Used in Explore for analysis of temperature abuse (or lack thereof) experienced by Parsyl devices.
* **Overall Note**: This table has been filtered to auto-exclude any excursions happening in the first hour of a shipment, and any excursions ending more than 30 days after the shipment end date. Typically excursions of this nature are invalid, so they are excluded here to increase accuracy.
* Elapsed Excursion Minutes: displays number of minutes a device was continuously above or below its specified acceptable temperature range. Does not indicate how far out of range the device was. Useful for aggregate analysis.
* Elapsed Excursion Days: displays number (or fraction) of days a device was continuously above or below its specified acceptable temperature range. Does not indicate how far out of range the device was. Useful for aggregate analysis.
* Excursion ID: refers to individual excursion event. This field is useful for excursion level analysis and assessing excursion volume. Use the 'count dsitinct' aggregation option in the 3 dot dropdown to find excursion volume. Useful for aggregate analysis.
* Excursion Start Date (Time, Month, Date, Quarter): refers to the recorded start date/time of an excursion. This field refers to UTC time only and no other specific time zone. Useful for aggregate analysis.
* Excursion Stop Date (Time, Month, Date, Quarter): refers to the recorded end date/time of an excursion. This field refers to UTC time only and no other specific time zone. Useful for aggregate analysis.
* Polarity: possible values are "above" and "below". Excursions marked as "above" in the polarity field were above their designated temp range, and excursions marked as 'below" in the polarity field were below their designated temp range. Useful for aggregate analysis.
* Severity: possible values are 0, 1, and 2. This field indicates (based on the device's profile) whether an excursion constituted a normal excursion (marked as 0), a warning (marked as 1), or an alarm (marked as 2). Useful for aggregate analysis.

## Shipment Data Status Table: Used in Explore to assess device offload rate at a shipment and company level.
* Shipment ID: refers to individual shipment record. In the context of this table, this field is useful in creating fact tables to specifically assess problematic shipments that are not offloading all their devices. For example, a user may select 'shipment id', 'total shipment devices' and 'total offloaded devices' from this table and see, on a shipment by shipment basis, how many devices were assigned to each shipment and how many successfully offloaded. Useful for fact finding or aggregate analysis.
* Total Offloaded Devices: counts the numbers of devices that have made at least one successful non-null temperature offload into the data lake. This can be found for specific shipments if shipment id is also selected, or for specific time ranges if shipment arrival times are selected instead. Useful for aggregate analysis.
* Total Shipment Devices: counts the number of devices assigned to either the chosen shipment or shipments within a time range. Useful for aggregate analysis.

## Average Excursions per Device (Shipments): Used in Explore to assess the average excursions experienced per device, for shipment devices.
* Shipment ID: refers to individual shipment record. This field is useful for shipment level analysis and assessing shipment volume. Use the 'count distinct' aggregation option in the 3 dot dropdown next to this field to find shipment volume. Useful for fact finding or aggregate analysis.
* Severity: possible values are 0, 1, and 2. This field indicates (based on the device's profile) whether an excursion constituted a normal excursion (marked as 0), a warning (marked as 1), or an alarm (marked as 2). Useful for aggregate analysis.
* Exc per Dev: calculates the average number of excursions recorded per device. This allows for shipments with different numbers of devices to be compared accurately, and avoids the problem of a shipment appearing to have more excursions because it has more devices. If a user needs to take this calculation one step further, they should divide the number of excursions per device by the count of shipments arriving on a given date or within a given month. This will yield the "average excursions per device per shipment" metric that is most accurate for comparing many shipments to each other.

## Company Table: Used in Explore for context information around involved companies.
* Name: refers to company name as it appears on the Parsyl web app. Useful for aggregate analysis and filter creation.
* Description: not always populated, but may provide useful context information for the chosen company. Useful for fact-finding.

## Device Data: Used in Explore for analysis of raw temperature data recorded by devices. Pulls from data lake--expect longer runtimes when selecting fields from this table.
* **Note**: This table, as of May 2022, only pulls the most recent 6 months of temperature data to improve runtimes.
* Date Time Filter: should be used to restrict data desired from this field to anytime after Jan 1, 2017 at a bare minimum, but it would be prudent for users to apply this filter to restrict data to the past year if analysis allows.
* Event Datetime (Date, Time): records the date and time at which a given temperature was recorded. This can be used to restrict data to a time range relevant for analysis. This filter should be used to create a time window (using the 'between' parameter) wherever possible as it will improve loading time. Useful for aggregate analysis.
* Humidity: records the relative (%) humidity experienced by the device at the chosen event datetime. Useful for aggregate analysis.
* Temperature: records the temperature in degrees Celsius experienced by the device at the chosen event datetime. Useful for aggregate analysis.
* Shipment Mode: yes/no field that is "yes" when temperature data is being actively recorded, and no when no temperature data is being recorded. Useful for aggregate analysis.
* Switch to Shipment: Yes/No field that is "yes" when a trek pro is physically switched on. Switch to shipment will record a "yes" *before* Shipment Mode will record a yes because there is typically a delay between when a device is turned on and when it begins recording temperatures. Useful for aggregate analysis.
* Switch to Storage: Yes/No field that is "yes" when a trek pro is physically switched off. Useful for aggregate analysis.
* 25 Perc Temp: calculated temperature field that records the temperature representing the 25th percentile in a given window, or the value at which 25% of temperature readings lie below that value. Useful for aggregate analysis, particularly when constructing box plots.
* 75 Perc Temp: calculated temperature field that records the temperature representing the 75th percentile in a given window, or the value at which 75% of temperature readings lie below that value. Useful for aggregate analysis, particularly when constructing box plots.
* Avg Temp: represents average temperature in a given window. Useful for in aggregate analysis.
* Max Temp: represents the highest temperature in a given window. Useful for in aggregate analysis.
* Min Temp: represents the lowest temperature in a given window. Useful for in aggregate analysis.
* Med Temp: represents the median temperature in a given window, or the middle number in a sorted (ascending or descending) list of the temperature in that given window. Useful for aggregate analysis.

## Container Data Status: Used in Explore to assess device offload rate at a storage container and company level.
* Container ID: unique identifier for a single storage container, often a fridge, freezer, or vaccine carrier. In the context of this table, this field is useful in creating fact tables to specifically address problemating containers that are not offloading all their devices. For example, a user may select 'container id', 'total associated devices' and 'total devices offloading' from this table and see, on a container by container basis, how many devices were assigned to each container and how many successfully offloaded. Useful for fact finding or aggregate analysis.
* Total Associated Devices: integer field, counts the number of devices associated with the chosen container. Useful for aggregate analysis.
* Total Devices Offloading: integer field, counts the number of devices associated with the chosen container that have made at least once successful non-null temperature offload into the data lake. Useful for aggregate analysis.

## Average Excursions per Device (Storage): Used in Explore to assess the average excursions experienced per device, for storage devices.
* Exc per Dev: calculates the average number of excursions recorded per device. This allows for containers with different numbers of devices to be compared accurately, and avoids the problem of a container appearing to have more excursions because it has more devices. If a user needs to take this calculation one step further, they should divide the number of excursions per device by the count of containers for a given excursion start date. This will yield the "average excursions per device per container" metric that is most accurate for comparing many containers to each other. Useful for aggregate analysis.
* Severity: possible values are 0, 1, and 2. This field indicates (based on the device's profile) whether an excursion constituted a normal excursion (marked as 0), a warning (marked as 1), or an alarm (marked as 2). Useful for aggregate analysis.
* Container ID: unique identifier for a single storage container, often a fridge, freezer, or vaccine carrier. Useful for aggregate analysis.

## Device Upload Table: Used in Explore to assess different device offload methods.
* Gateway ID: populated if a given offload took place via a gateway (or passport). Best used via a "is null" or "is not null" filter to calculate upload volume by each method. Useful for aggregate analysis.
* User ID: populated if a given offload took place via manual offload. Best used via a "is null" of "is not null" filter to calculate upload volume by each method. Useful for aggregate analysis.
* Upload Date (Date, Time, Month): timestamps when a device upload occurred. This field refers to UTC time only and no other specific time zone. Useful for aggregate analysis.
