{% docs table_shipment_unified %}
#Thought Process and Approach
* Shipment_unified will exist in the prod_silver database as a union table between carrier_shipments, skycell_shipments, and arm_shipments. In its first iteration, it will serve as the lowest common denominator between all 4 tables. This will accommodate the most likely use cases of this unified data, which is reporting on and building models with the fields that are common between all 4 data sets. In creating the shipment_unified table, I will take the following approach:
* In choosing columns from 3rd party data sources to union to the shipment table, I will either choose columns that have explicit overlap with the existing shipment table, or I will choose columns from the 3rd party sources that do not currently exist in the shipment table, but have use in the near future.  
* An additional column will be added entitled “data_source”, and each row will have a tag describing the source as one of ‘parsyl’, ‘arm’, ‘carrier’, or ‘skycell’. This will allow for easy attribution of data sources and easy filtering of sources where needed. 
* To facilitate easy filtering of older 3rd party data, an “__ingested_at”  column will be added to the upstream bronze tables for each 3rd party source with the timestamp referring to the approximate time the data was first received by the Parsyl data team. This timestamp will be set in the bronze table as the current timestamp in whatever job ingests the data, and the timestamp will update if/when new data are ingested. Timestamps not present on 3rd party data will be synthetically created in the corresponding silver table. This date will allow data team members to exercise judgment as to what constitutes stale 3rd party data, as some 3rd party sources will be providing new data to Parsyl, and others will not. 
* 3rd party columns that have explicit conceptual overlap with the shipment table will be renamed to match the shipment table. 
    * Example: carrier_shipments.start_latitude is analogous to shipment.origin_lat. Data from carrier_shipments.start_latitude will be renamed to origin_lat and unioned below existing shipment.origin_lat data. 
* Some 3rd party columns do not have explicit conceptual overlap with the shipment table, but do have potential for future usage in the shipment_unified table. These columns will be renamed to match naming patterns in the shipment table, but may only be populated for the 3rd party source initially. 
    * Example: carrier_shipments.start_county does not have a corollary in the shipment table. However, future work on location data within the shipment table may allow for the development of county-level location data. Therefore, this column would be renamed to “origin_county” to match the origin/destination naming framework on the shipment table, and the column would be populated for carrier-related rows, but null for Parsyl shipment rows. 



#Recommendations for Downstream Use of shipment_unified

* Downstream models involving shipment data should be constructed
using shipment_unified and not shipment, provided that the 
data analytics or data science question at hand is not specific
to Parsyl data. 
    * Examples:
        * Use shipment_unified when the question is similar in scope (though not necessarily content) to: “Can we predict shipment temperature abuse rate based on goods?” 
        * Use shipment when the question is similar in scope (though not necessarily content) to: “How many shipments of each goods category have Parsyl devices monitored this year?” 
* Downstream uses of the shipment_unified table should always make use of dbt’s {{ref}} function to ensure connections between shipment_unified and derivative views are recorded in the DAG. 
* Models created using shipment_unified should never reference any of shipment_unified’s component tables. 
{% enddocs %}