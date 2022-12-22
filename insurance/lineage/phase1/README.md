# Lineage Phase 1
### 2022-10-26

## Contributors

Stakeholders:  Ben Hubbard, Julie Mcpherson, Gavin Spencer

Data Scientist: Alex McDougal

Data Analyst: Faith Lierheimer

## Project Scope

OKRs
- Create a dashboard of Lineage inventory data to aid the underwriters in making data-driven decisions when quoting Lineage customers. 

<a href="https://docs.google.com/document/d/1v_6mp-h92GRu1siC9USXZKRnUo0LdJkOaL8TLJNXle4/edit?usp=sharing">Scope Document</a>

<a href="https://docs.google.com/spreadsheets/d/1DGy33gXMaVNzUUqfLt-yr-1z-Opj755niyHUmjUsLWo/edit?usp=sharing">Dashboard Specs</a>

Project work is tracked in <a href="https://parsyl.atlassian.net/browse/DATA-422">this epic </a>.

## Input Data

The dashboard was developed using the POC data (see POC folder README) and then the tables and dashboard were updated to include the full Lineage dataset.
Lineage's data is a unification of multiple warehouse management systems from many different warehouses. They have combined the tables from these systems into a central database. The below tables are mirrors of tables in that database.

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.lineage_facility">prod_bronze.lineage_facility</a>: List of all facilities including addresses, rough categorization

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.lineage_item">prod_bronze.lineage_item</a>: Table of all unique items that are transported through Lineage warehouses

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.lineage_inbound_order_details">prod_bronze.lineage_inbound_order_details</a>: Inbound shipments received at Lineage warehouses

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.lineage_outbound_order_details">prod_bronze.lineage_outbound_order_details</a>: Outbound shipments sent from Lineage warehouses

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.lineage_pallet_transactions">prod_bronze.lineage_pallet_transactions</a>: Table of pallet transactions within all available Lineage facilities. Used to link inbound and outbound shipments.
  
 <a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.lineage_code_lookup">prod_bronze.lineage_code_lookup</a>: Helper table to decode the columns Tonnage Group, Freight Type, and Room Type in lineage_item. 
        Select the appropriate section of the lookup table depending on the column you want to decode. 
        
## Model

In general this is a statistics exercise. The majority of the work was spent creating the prod-silver versions of the lineage_inventory and lineage_facility tables. The code for creating these tables can be seen <a href="https://github.com/parsyl/data-team/tree/dev/dbt/models/silver/lineage">here</a>.

Commodity Categorizations
- I used a vector similarities technique (developed by Andrew, fine-tuned by Patrick) to assign commodity categories. 
  - I created two prod-bronze tables, one for the POC data and one for the phase 1 data. Currently the prod-silver.lineage_inventory table is using the POC data but will be switched over once the full Lineage inventory dataset is ingested. 
  - Basic steps for the phase 1 data (same process, slightly different identifiers and score cutoff for POC data):
    - Clean abbreviations by selecting the word from a corpus of product descriptions that has the shortest string edit distance to the abbreviation.
    - Calculate vector similarity between cleaned product description and each commodity category. Select category with the highest similarity score.
    - Produce prod-bronze table with one commodity category per unique combo of description and item_category_description (equivalent to customer name in more cases). Includes vector similarity score for the top commodity category.
    - Based on notebook phase1/04-commodity-nlp-dataset, label accuracy section plot, I recommend to cut off the similarities at 0.65 for best trade-off between completeness and accuracy. But all description - item_category_description pairs are included in the prod-bronze table so that this can be tuned more adaptively.
- I explored fine-tuning a RoBERTa model to categorize the commodities. 
  - I chose RoBERTa because it's a popular transformer model and it is trained to be case-sensitive, which I thought might be useful for understanding the abbreviated Lineage product names.
  - I generated labels using the vector similarity approach and only giving it those with vector similarities > 0.8 to ensure that the labels were as accurate as possible.
  - The model performs well. The real limitation here is the labels. Obviously using the labels created via vector similarities isn't perfect, but does nicely prove that an NLP model is capable of parsing through the abbreviations in the Lineage descriptions. 
  - Regarding the labels, it is difficult to even label by hand. There are no clear rules for when a product crosses the line from a raw food into a processed food. I think the processed label is unhelpful and should be modified. 
  - For long term development of a food categorization, we would first need to invest significant time into refining the categories. Alternately, there may be an existing taxonomy we could purchase. However, we would want to consider if such a taxonomy is useful for insurance. Per discussions with Gavin, the ultimate goal would be to sort goods so that we can assign temperature bands and so that we can differentiate levels of risk.
  - Long term, we could also pursue an alternate model that uses description ngrams plus tabular data from the Lineage tables (e.g., weights, box sizes, temperatures). It's not clear to me how to combine tabular meta-deta with text descriptions. More research is needed.




## Outputs
<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.lineage_item_temperatures">prod_bronze.lineage_item_temperatures</a>: Created in 07-commodity-temps. Contains the 1-sigma confidence interval and median of each unique product's probe temperatures. Weighted by the number of pallets in each shipment. This table is used to calculated the temperature category for each Lineage item using the assumption that the average shipment arrives at the correct temperature. Updated nightly after the input Lineage tables are updated.

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.lineage_temperatures">prod_bronze.lineage_temperatures</a>: Old version of lineage_item_temperatures. Created with the original Lineage data share. Use lineage_item_temperatures as the current table.

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.lineage_commodities">prod_bronze.lineage_commodities</a>: Created in phase1/06-commodity-phase1. One commodity category per unique product description in the Lineage inventory table. A score for each product category is also provided, which allows the user to filter the table to only high scoring categorizations if a higher confidence list of categories is required. Updated nightly after the input Lineage tables are updated.

<a href="https://dbt.data.parsyl.com/#!/source/source.parsyl.prod_bronze.lineage_commodities_poc">prod_bronze.lineage_commodities_poc</a>: Created in phase1/06a-commodity-poc. Same process as lineage_commodities but uses the initial data dump from Lineage.

<a href="https://dbt.data.parsyl.com/#!/model/model.parsyl.lineage_inventory">prod_silver.lineage_inventory</a>

<a href="https://dbt.data.parsyl.com/#!/model/model.parsyl.lineage_facility">prod_silver.lineage_facility</a>

## Implementation
<a href="https://parsyl.cloud.looker.com/dashboards/42">Looker Dashboard</a>


